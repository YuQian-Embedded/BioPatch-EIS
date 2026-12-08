# BioPatch-EIS

**Wearable 4-Electrode Bioimpedance Spectroscopy ($0.015\text{ Hz} \sim 200\text{ kHz}$) & Smart Hydrogel Wound Monitoring System**  
*可穿戴四电极超宽频生物阻抗谱智能创面监测硬件与嵌入式系统*

---

## 系统形态与结构设计 (System Overview)

为了解决传统刚性监测模块压迫创面、两电极受水凝胶接触极化干扰严重、功耗高与体积大等痛点，**BioPatch-EIS** 采用**“可循环复用超薄主控胶囊 + 零有源器件纯软延长 FPC 电极耗材”**分离式架构：

| 整机装配建模渲染 | 五层爆炸结构拆解 |
| :---: | :---: |
| ![整机渲染图](docs/assets/device_3d_assembled_render.jpg) | ![爆炸结构图](docs/assets/device_exploded_structure.jpg) |

---

## 核心硬件选型架构 (Hardware Architecture)

| 子系统 | 锁定型号 (立创现货) | 封装规范 | 核心技术指标与创新价值 |
| :--- | :--- | :--- | :--- |
| **无线主控 SoC** | Nordic **`nRF52833-QDAA-R`** | QFN-40 ($5\times 5\text{ mm}$) | 64 MHz Cortex-M4F (带硬件 FPU)，BLE 5.1/5.3，支持在机 Cole-Cole 参数反演 |
| **生物阻抗 AFE** | ADI **`AD5941BCPZ-RL7`** | LFCSP-48 ($7\times 7\text{ mm}$) | 支持 $0.015\text{ Hz} \sim 200\text{ kHz}$ 真四电极抗极化扫频，集成 16 位 ADC、TIA 与开关矩阵 |
| **电源与充电 PMIC** | Nordic **`nPM1100-QDAA-R`** | QFN-24 ($4\times 4\text{ mm}$) | `30 kΩ -> 20 mA` (0.5C) 安全快充 + 92% Buck 输出 `3.0 V` + 激活内置 JEITA 硬件温控 |
| **磁吸防反接** | 4× **`PMEG2010AEB`** + **`ESD5Z5.0T1G`** | SOD-523 | 无极性肖特基全桥（兼容通用磁吸线正反盲插，拔线后外触点零电压防汗液电解） |
| **分离式接口** | `0.5 mm` 8-Pin 下接翻盖 ZIF | 高度 $1.0\text{ mm}$ | 内置 Pin 3 / Pin 8 双地线隔离墙，隔断长排线高频激发端与高阻传感端串扰 |
| **PCB 工艺** | **0.8 mm 4层 FR-4** + **2层纯软 FPC** | 全 0402 阻容 | 单面经济型 SMT 量产友好；L2 完整实心不割裂地平面，“左模右数”物理分区 |

---

## 仓库目录结构 (Repository Structure)

```text
BioPatch-EIS/
├── CLAUDE.md                 # AI 协同上下文锚点 (核心芯片规格、QFN40 引脚禁区与当前进度)
├── README.md                 # 项目主页说明
├── .gitignore                # 屏蔽编译中间件、仿真巨型波形与密钥
├── .github/workflows/ci.yml  # GitHub Actions 云端自动化断言门禁
├── hardware/
│   ├── smart_bandage_lceda_schematic_guide.md  # 嘉立创 EDA 自主绘图全关卡实校教程
│   ├── assets/               # NTC 导热过孔剖面图等设计图解
│   ├── baseline_ref/         # 原方案基线参考图纸 (DEMO(1).pdf 等)
│   ├── pcb_lceda/            # 嘉立创 EDA 原理图、PCB、BOM 与 Gerber 文件
│   └── cad_enclosure/        # 3D 打印胶囊外壳模型 (.stl / .step)
├── firmware/                 # nRF52833 + AD5941 嵌入式 C 固件
├── software/                 # Python BLE 接收上位机与 Nyquist 实时可视化
├── simulation/               # LTspice 电路仿真 (.asc)、Cole-Cole 拟合算法与实验 CSV
├── docs/
│   ├── assets/               # 3D 装配图与爆炸结构图
│   ├── datasheets/           # 核心器件 Datasheet 手册
│   ├── proposal/             # 项目背景文档
│   └── team_guide/           # 团队 GitHub 协同交互页与 4 张微信科普长图
└── tests/                    # 全系统硬件参数自动化断言验证套件
```

---

## 快速验证与团队协作铁律 (Quick Check & Team Rules)

### 1. 运行自动化硬件参数终审测试
```bash
python tests/run_all_tests.py
```

### 2. 团队工程铁律（必读教程：[网页版指南](docs/team_guide/github_team_guide.html)）
1. **本地跑通再合入 `main`**：开发调试请在个人分支（如 `feat/hw-rearch-v1`）进行，确认本地测试/编译 0 报错后再发起 Pull Request 合入 `main`。
2. **用规范 `commit` 代替手工周报**：提交前缀规范使用 `hw:` / `fw:` / `sw:` / `sim:` / `test:` / `doc:`，汇报时通过 `git log` 一键提取工作时间线。
