# ThreadFit · Apple Silicon CPU

从仓库根目录的 ThreadFit 子目录运行。上游 ac950bb2507a61a7285b34988dc88287b870fdaa，MIT © 2026 ThreadFit contributors。AC03 资产仅供本地研究，见 examples/ac03/sample/SAMPLE.md。以下原生测试使用代码生成的独立数据。

## 本地构建与回归

使用原生 arm64 Python、Xcode 命令行工具和 NumPy。已有 NumPy 2.3.5 时可直接指定解释器。每次用新目录，保留失败记录。

```bash
cd ThreadFit
R=$(mktemp -d)
python3 -m venv "$R/env"
P="$R/env/bin/python"
"$P" -m pip install numpy==2.3.5
"$P" -B build.py
"$P" -B macos/audit.py
"$P" -B check.py "$R/run" --bench
"$P" -B inspection/test_sleep.py
"$P" -B macos/verify.py "$R/pair" > "$R/pair.json"
(cd .. && node examples/ac03/replay.cjs && node examples/ac03/study.cjs)
```

build.py 在 Darwin 调用 clang++ C++17，关闭浮点收缩，选择上游 FIT_SCALAR 和标准 C 导出。Windows 仍走 MSVC、AVX2、原 DLL 名和可选 OpenGL。四个库位于 runtime/src。ThreadFit 和 Accelerated 各自编译 Flow 与 Surfaces，Crowd 和 Priority 编译多实例调度，后两组变体沿用 FAST_TIER。ctypes 使用绝对路径。C ABI 用 Cdecl、32 位 int/float、指针宽度的句柄和对齐的任务结构。macOS 由系统调度线程。AVX2 八路投影专用的单件 worker pool 在标量模式下不可用，跳过 LinkWorkers，WorkerStatus 返回 0。多个实例仍可用 Crowd。未加入 NEON 专用实现、Metal 或 GPU 修正。

verify.py 使用两个独立的 14×10 网格、60 Hz、4 子步。相向风场下比较仅搜索和已知拓扑对应点补充支撑，后者只适用于有可靠对应关系的衣层。每帧对最终两层显示三角形做包围盒筛选和分离轴检测。对应点 Y 差是单轴量。该检查不覆盖帧间连续碰撞、自交或任意版型。输出中 search_only_control 保留失败，reference 和 accelerated 须通过。计时预热 30 步后测 600 步，fit_step_ctypes 另开同参数实例，包含跨语言开销。step_no_draw 含 Python 输入，draw_update 为 CPU 显示重建，total_wall 和 process_cpu 覆盖两者。均不含渲染。

## C# 与 Unity 2022.3

用 arm64 .NET 9 SDK。compile.sh 读取安装的 Editor 和 Mac Mono Player 引用，默认 Unity 目录见下方。单独的 ABI 测试读入 courier 双层资产。

```bash
dotnet build macos/abi -o "$R/abi" --artifacts-path "$R/artifacts"
DYLD_LIBRARY_PATH="$PWD/runtime/src" dotnet "$R/abi/Smoke.dll" "$R/run/courier/Fabric.bytes"
export UNITY_CONTENTS=/Applications/Unity/Unity.app/Contents
bash macos/compile.sh
"$P" macos/project.py "$R/Smoke"
export THREADFIT_DATA="$R/run"
U="$UNITY_CONTENTS/MacOS/Unity"
# 仅 arm64 Editor 且已激活
"$U" -batchmode -nographics -quit -projectPath "$R/Smoke" -executeMethod ThreadFit.ThreadFitSmoke.Check -logFile "$R/editor.log"
# 在有许可且安装 Mac Standalone 支持的编辑器交叉构建
"$U" -batchmode -nographics -quit -projectPath "$R/Smoke" -executeMethod MacBuild.Run -logFile "$R/build.log"
APP="$R/Smoke/Build/MacSmoke.app"
lipo "$APP/Contents/MacOS/MacSmoke" -verify_arch arm64
arch -arm64 "$APP/Contents/MacOS/MacSmoke" -batchmode -nographics -logFile "$R/player.log"
grep 'THREADFIT PLAYER PASS' "$R/player.log"
```

生成器只写新目录。MacBuild 在该临时工程配置插件并保存空场景。先检查插件 Inspector，只启用 macOS ARM64 Editor 和 Standalone，关闭 Any Platform。Intel Editor 无法直接加载此库。已有测试目录时把 THREADFIT_DATA 指向含 courier、bed、fitted 的绝对路径。Player 由 MacRunner 调用 Check，失败返回 1。测试入口和自动退出脚本限独立工程使用。

集成时只需 Assets/Plugins/libAccelerated.dylib 和同程序集的 ThreadFitRuntime.cs、ThreadFitLayerPair.cs、ThreadFitLayers.cs。DllImport 使用 Accelerated。将同次生成的 Fabric.bytes 与 Fabric.mesh.bytes 作为两个 TextAsset 传入 ThreadFitRuntime，保持 60 Hz 固定步，首次 Step60 后读 Meshes，销毁时 Dispose。仿真为米制 Z 向上，绑定负责 Unity 坐标转换。多件独立服装按 docs/ORDERED.md 由内向外提交同一步支撑，复查最终显示面。
