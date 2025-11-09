import streamlit as st
import subprocess
import os
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime

st.set_page_config(page_title="gem5 DRAM Latency Tester", page_icon="⚙️")

st.title("⚙️ gem5 DRAM Latency Performance Tester")
st.write("Enter DRAM timing values and simulate how memory latency affects CPU performance.")
st.write("💡 **Tip:** Lower timing values = faster DRAM. Higher values = slower DRAM.")

st.markdown("---")

# ✅ Load history from CSV
history_file = "run_history.csv"
if os.path.exists(history_file):
    history = pd.read_csv(history_file)
else:
    history = pd.DataFrame(columns=["timestamp", "tCL", "tRCD", "tRP", "simSeconds", "cycles"])

# ✅ Helpful information section
with st.expander("ℹ️ What do these timings mean?"):
    st.write("""
    • **tCL (CAS Latency):** Time to deliver data after request. Lower = faster.
    • **tRCD:** Time to open a row. Usually similar to tCL.
    • **tRP:** Time to close row before next open. Higher = slower.
    """)

st.markdown("---")

# ✅ Initialize session state for preset values
if 'tcl' not in st.session_state:
    st.session_state.tcl = 14
if 'trcd' not in st.session_state:
    st.session_state.trcd = 14
if 'trp' not in st.session_state:
    st.session_state.trp = 14

# ✅ Quick preset buttons (placed before inputs so they update the values)
st.write("### ⚡ Quick Presets")
pc1, pc2, pc3 = st.columns(3)

if pc1.button("⚡ Fast (11-11-11)"):
    st.session_state.tcl = 11
    st.session_state.trcd = 11
    st.session_state.trp = 11

if pc2.button("⚙️ Standard (14-14-14)"):
    st.session_state.tcl = 14
    st.session_state.trcd = 14
    st.session_state.trp = 14

if pc3.button("🐌 Slow (22-22-22)"):
    st.session_state.tcl = 22
    st.session_state.trcd = 22
    st.session_state.trp = 22

st.markdown("---")

# ✅ Input fields with helper text + session state keys for preset functionality
col1, col2, col3 = st.columns(3)

with col1:
    tcl = st.number_input("tCL (CAS Latency)", min_value=1, max_value=50, value=st.session_state.tcl, help="Common values: 11, 14, 18, 22")

with col2:
    trcd = st.number_input("tRCD (Row to Column Delay)", min_value=1, max_value=50, value=st.session_state.trcd, help="Use same as tCL for balanced DRAM")

with col3:
    trp = st.number_input("tRP (Row Precharge Time)", min_value=1, max_value=50, value=st.session_state.trp, help="Higher = slower DRAM")

st.markdown("---")

# ✅ Button to trigger simulation
if st.button("🚀 Run Simulation", type="primary"):
    # ✅ Input validation
    if tcl <= 0 or trcd <= 0 or trp <= 0:
        st.error("❌ All timing values must be positive numbers!")
    elif tcl > 50 or trcd > 50 or trp > 50:
        st.warning("⚠️ Warning: Values above 50 are unusual and may cause long simulation times.")
    else:
        st.info(f"⏳ Running gem5 simulation with timings: tCL={tcl}, tRCD={trcd}, tRP={trp}")
        st.write("Please wait... This can take a few seconds to a few minutes depending on your system.")
        
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        status_text.text("Setting up simulation directory...")
        progress_bar.progress(10)
        
        out_dir = f"run_{tcl}_{trcd}_{trp}"
        if not os.path.exists(out_dir):
            os.makedirs(out_dir)
        
        status_text.text("Starting gem5 simulation...")
        progress_bar.progress(30)
        
        cmd = [
            "/home/fox_/gem5/build/X86/gem5.opt",
            "-d", out_dir,
            "configs/my_dram_latency.py",
            f"--tcl={tcl}",
            f"--trcd={trcd}",
            f"--trp={trp}",
        ]
        
        # ✅ Run gem5
        run = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        
        status_text.text("Simulation complete! Processing results...")
        progress_bar.progress(80)
        
        # ✅ Show console output for transparency
        with st.expander("🔍 gem5 Console Output (Click to expand)"):
            st.text(run.stdout)
            if run.stderr:
                st.text("STDERR:")
                st.text(run.stderr)
        
        stats_path = os.path.join(out_dir, "stats.txt")
        
        progress_bar.progress(90)
        
        # ✅ Error Handling
        if not os.path.exists(stats_path):
            progress_bar.progress(100)
            st.error("❌ Simulation failed. stats.txt not found.")
            st.error("**Possible causes:**")
            st.write("- Incorrect gem5 path")
            st.write("- Missing config file: configs/my_dram_latency.py")
            st.write("- Invalid DRAM timings")
            st.write("- gem5 compilation error")
            st.info("💡 Check the console output above for error details.")
        else:
            # ✅ Parse stats
            with open(stats_path, "r") as f:
                data = f.read()
            
            def extract(stat):
                for line in data.splitlines():
                    if stat in line:
                        parts = line.split()
                        if len(parts) >= 2:
                            return parts[1]
                return None
            
            sim_time = extract("simSeconds")
            cycles = extract("system.cpu.numCycles")
            
            # ✅ Save this run to history
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            new_row = {
                "timestamp": timestamp,
                "tCL": tcl,
                "tRCD": trcd,
                "tRP": trp,
                "simSeconds": float(sim_time) if sim_time else None,
                "cycles": float(cycles) if cycles else None
            }
            history = pd.concat([history, pd.DataFrame([new_row])], ignore_index=True)
            history.to_csv(history_file, index=False)
            
            progress_bar.progress(100)
            status_text.text("✅ Complete!")
            
            st.success("✅ Simulation Complete!")
            
            # ✅ Display results in columns
            result_col1, result_col2 = st.columns(2)
            
            with result_col1:
                st.metric("Simulation Time", f"{sim_time} seconds" if sim_time else "N/A")
            
            with result_col2:
                st.metric("CPU Cycles", cycles if cycles else "N/A")
            
            st.markdown("---")
            
            # ✅ Download results
            st.subheader("💾 Download Results")
            
            with open(stats_path, "r") as f:
                stats_content = f.read()
            
            st.download_button(
                label="Download Full Stats (stats.txt)",
                data=stats_content,
                file_name=f"stats_tcl{tcl}_trcd{trcd}_trp{trp}.txt",
                mime="text/plain"
            )

# ✅ COMPARISON GRAPH - Show history of all runs
if len(history) > 0:
    st.markdown("---")
    st.subheader("📊 Comparison of All Runs")
    
    # Create labels for x-axis
    labels = [f"{int(row['tCL'])}-{int(row['tRCD'])}-{int(row['tRP'])}" 
              for _, row in history.iterrows()]
    
    sim_times = history['simSeconds'].values
    
    # Filter out None values
    valid_indices = [i for i, val in enumerate(sim_times) if val is not None]
    if len(valid_indices) > 0:
        valid_labels = [labels[i] for i in valid_indices]
        valid_times = [sim_times[i] for i in valid_indices]
        
        fig, ax = plt.subplots(figsize=(10, 5))
        bars = ax.bar(range(len(valid_times)), valid_times, color='skyblue', edgecolor='navy', alpha=0.7)
        
        ax.set_xticks(range(len(valid_times)))
        ax.set_xticklabels(valid_labels, rotation=45, ha='right')
        ax.set_ylabel("Execution Time (seconds)", fontsize=12)
        ax.set_xlabel("DRAM Timing Configuration (tCL-tRCD-tRP)", fontsize=12)
        ax.set_title("DRAM Timing Comparison - All Runs", fontsize=14, fontweight='bold')
        
        # ✅ Dynamic y-axis scaling to show differences clearly
        if len(valid_times) > 0:
            min_time = min(valid_times)
            max_time = max(valid_times)
            range_time = max_time - min_time
            
            if range_time > 0:
                # Set y-axis to show differences clearly
                ax.set_ylim([min_time * 0.95, max_time * 1.05])
            else:
                # All values are the same, use default scaling
                ax.set_ylim([0, max_time * 1.2])
        
        # Add value labels on bars
        ax.bar_label(bars, fmt='%.6f', padding=3, fontsize=9)
        
        ax.grid(axis='y', alpha=0.3, linestyle='--')
        plt.tight_layout()
        st.pyplot(fig)
        
        # ✅ Show data table
        st.write("### 📋 Stored Results")
        display_history = history[['timestamp', 'tCL', 'tRCD', 'tRP', 'simSeconds', 'cycles']].copy()
        display_history['simSeconds'] = display_history['simSeconds'].apply(lambda x: f"{x:.6f}" if pd.notna(x) else "N/A")
        display_history['cycles'] = display_history['cycles'].apply(lambda x: f"{int(x)}" if pd.notna(x) else "N/A")
        st.dataframe(display_history, use_container_width=True)
        
        # ✅ Performance insights
        st.markdown("---")
        st.subheader("📝 Performance Insights")
        
        if len(valid_times) > 1:
            fastest_idx = valid_indices[valid_times.index(min(valid_times))]
            slowest_idx = valid_indices[valid_times.index(max(valid_times))]
            
            fastest_config = f"{int(history.iloc[fastest_idx]['tCL'])}-{int(history.iloc[fastest_idx]['tRCD'])}-{int(history.iloc[fastest_idx]['tRP'])}"
            slowest_config = f"{int(history.iloc[slowest_idx]['tCL'])}-{int(history.iloc[slowest_idx]['tRCD'])}-{int(history.iloc[slowest_idx]['tRP'])}"
            
            speedup = (max(valid_times) / min(valid_times) - 1) * 100
            
            col1, col2 = st.columns(2)
            with col1:
                st.success(f"⚡ **Fastest:** {fastest_config} ({min(valid_times):.6f}s)")
            with col2:
                st.warning(f"🐢 **Slowest:** {slowest_config} ({max(valid_times):.6f}s)")
            
            st.info(f"💡 **Performance difference:** {speedup:.2f}% faster with optimal timings")
        
        # Clear history button
        if st.button("🗑️ Clear History"):
            os.remove(history_file)
            st.rerun()
    else:
        st.info("No valid simulation results in history yet. Run a simulation to see comparisons!")

st.markdown("---")
st.caption("Built with gem5 | Powered by Streamlit")
