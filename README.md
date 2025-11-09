# 🚀 gem5 DRAM Latency Tester

An interactive web-based tool for testing and visualizing how DRAM timing parameters affect CPU performance using gem5 simulator.

![gem5](https://img.shields.io/badge/gem5-Simulator-blue)
![Python](https://img.shields.io/badge/Python-3.8+-green)
![Streamlit](https://img.shields.io/badge/Streamlit-UI-red)

## 📋 Overview

This project provides an intuitive Streamlit interface to:
- Configure DRAM timing parameters (tCL, tRCD, tRP)
- Run gem5 simulations with custom DRAM configurations
- Compare performance across multiple runs
- Visualize the impact of memory latency on CPU performance

## ✨ Features

- **🎯 Quick Presets**: One-click configurations for Fast (11-11-11), Standard (14-14-14), and Slow (22-22-22) timings
- **📊 Comparison Graphs**: Visual comparison of all simulation runs with dynamic scaling
- **📈 Performance Insights**: Automatic detection of fastest/slowest configurations
- **💾 History Tracking**: CSV-based storage of all simulation results with timestamps
- **🎨 Interactive UI**: Clean, professional interface built with Streamlit
- **⚡ Real-time Progress**: Live feedback during simulation execution

## 🛠️ Prerequisites

### Required Software
- **gem5 Simulator**: Build with X86 architecture support
  ```bash
  git clone https://github.com/gem5/gem5.git
  cd gem5
  scons build/X86/gem5.opt -j$(nproc)
  ```

- **Python 3.8+** with pip
- **WSL2** (if running on Windows)

## 📦 Installation

### 1. Clone this repository
```bash
git clone https://github.com/Amay-Git101/DRAM_Latency_Tester.git
cd DRAM_Latency_Tester
```

### 2. Create virtual environment
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows WSL: source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install streamlit pandas matplotlib
```

### 4. Configure gem5 path
Edit `app.py` and update the gem5 path on line 95:
```python
"/path/to/your/gem5/build/X86/gem5.opt"
```

Also update the config path to point to `my_dram_latency.py`:
```python
"my_dram_latency.py"  # or full path
```

## 🚀 Usage

### Linux/WSL
```bash
source venv/bin/activate
streamlit run app.py
```

### Windows (using batch file)
Double-click the `Launch_gem5_DRAM_Tester.bat` file on your desktop.

The app will automatically open in your browser at `http://localhost:8501`

## 📖 How to Use

1. **Select DRAM Timings**:
   - Use quick presets or manually adjust tCL, tRCD, tRP values
   - Lower values = faster DRAM performance
   - Higher values = slower DRAM performance

2. **Run Simulation**:
   - Click "🚀 Run Simulation"
   - Wait for gem5 to complete (typically 30-60 seconds)

3. **View Results**:
   - See execution time and CPU cycles
   - Compare with previous runs in the graph
   - Check performance insights

4. **Compare Configurations**:
   - All runs are automatically saved
   - Visual comparison shows performance differences
   - Identify optimal DRAM settings

## 📊 Understanding DRAM Timings

- **tCL (CAS Latency)**: Time delay between read command and data availability
- **tRCD (Row to Column Delay)**: Time to open a row in memory
- **tRP (Row Precharge Time)**: Time to close a row before opening another

**Example Configurations**:
- **Gaming/Performance**: 11-11-11 (low latency)
- **Standard/Balanced**: 14-14-14 (typical DDR3)
- **Power Saving**: 22-22-22 (higher latency, lower power)

## 📁 Project Structure

```
DRAM_Latency_Tester/
├── app.py                    # Main Streamlit application
├── my_dram_latency.py        # gem5 configuration script
├── Launch_gem5_DRAM_Tester.bat  # Windows launcher (optional)
├── run_history.csv           # Simulation results (auto-generated)
├── run_*/                    # gem5 output directories (auto-generated)
└── README.md                 # This file
```

## 🔧 Configuration

### Customizing gem5 Simulation

Edit `my_dram_latency.py` to modify:
- CPU type (line 51): `X86TimingSimpleCPU`
- Memory size (line 28): `512MB`
- Clock frequency (line 24): `1GHz`
- DRAM type (line 37): `DDR3_1600_8x8`

### Changing Workload

Replace the test program (line 71):
```python
hello_path = 'tests/test-progs/hello/bin/x86/linux/hello'
```

## 📊 Sample Results

| Configuration | Execution Time | CPU Cycles | Performance |
|---------------|----------------|------------|-------------|
| 11-11-11      | 0.000051s      | 51,000     | ⚡ Fastest  |
| 14-14-14      | 0.000053s      | 53,000     | ✅ Good     |
| 22-22-22      | 0.000058s      | 58,000     | 🐢 Slower   |

## 🎓 Educational Use

Perfect for:
- Computer Architecture courses
- Performance analysis labs
- Memory hierarchy demonstrations
- gem5 simulator tutorials
- Undergraduate/graduate presentations

## 🐛 Troubleshooting

### "stats.txt not found"
- Check gem5 path in `app.py`
- Verify gem5 is compiled: `build/X86/gem5.opt`
- Ensure `my_dram_latency.py` is in correct location

### "Module not found"
```bash
pip install streamlit pandas matplotlib
```

### Permission denied
```bash
chmod +x my_dram_latency.py
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📝 License

This project is open source and available under the MIT License.

## 👨‍💻 Author

Created by Amay for educational purposes in Computer Architecture.

## 🙏 Acknowledgments

- gem5 Simulator Team
- Streamlit Framework
- Computer Architecture Community

## 📧 Contact

For questions or issues, please open a GitHub issue.

---

**⭐ If you find this useful, please star the repository!**
