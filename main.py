import streamlit as st
import pandas as pd
import plotly.express as px
from collections import Counter
import base64
import os

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="BioAutomate - Sequence Analyzer", layout="wide", page_icon="🧬")

# --- CSS / THEME ---
st.markdown("""
<style>
    .reportview-container .main .block-container{
        padding-top: 2rem;
    }
    .metric-card {
        background-color: #f8f9fa;
        border-radius: 10px;
        padding: 20px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        text-align: center;
        margin-bottom: 20px;
    }
</style>
""", unsafe_allow_html=True)

# --- HEADER ---
def get_base64_of_bin_file(bin_file):
    with open(bin_file, 'rb') as f:
        data = f.read()
    return base64.b64encode(data).decode()

img_path = "Bioautomate.png"
if os.path.exists(img_path):
    img_base64 = get_base64_of_bin_file(img_path)
    header_style = f"background-image: linear-gradient(rgba(255, 255, 255, 0.75), rgba(255, 255, 255, 0.75)), url('data:image/png;base64,{img_base64}'); background-size: cover; background-position: center; border-radius: 10px; padding: 2rem; box-shadow: 0 4px 6px rgba(0,0,0,0.1);"
else:
    header_style = ""

st.markdown(f"""
<div style="text-align: center; margin-bottom: 1rem; {header_style}">
    <img src="https://img.icons8.com/color/96/000000/dna-helix.png" width="80" style="vertical-align: middle; margin-right: 10px;">
    <h1 style="display: inline-block; vertical-align: middle; margin-bottom: 0; color: #111; text-shadow: 2px 2px 4px rgba(255,255,255,0.9);">BioAutomate</h1>
    <p style="font-size: 1.2rem; color: #222; margin-top: 10px; font-weight: 500; text-shadow: 1px 1px 3px rgba(255,255,255,0.9);">Your minimalist, all-in-one DNA and RNA sequence composition dashboard.</p>
</div>
""", unsafe_allow_html=True)
st.divider()

# --- INPUT SECTION ---
st.subheader("📥 Input Data")
st.markdown("Choose whether to upload a FASTA file or paste your raw sequence directly.")

with st.form("sequence_input_form"):
    input_col1, input_col2 = st.columns(2)

    with input_col1:
        upload_file = st.file_uploader("Option 1: Upload a FASTA file", type=["fasta", "fa", "txt"])
        st.info("💡 Ensure your file follows proper FASTA formatting (e.g. sequences starting with '>').")

    with input_col2:
        pasted_seq = st.text_area("Option 2: Paste Raw Sequence or FASTA text", height=125, placeholder="ATGCGTGCA...")
        
    submit_button = st.form_submit_button("Run Analysis", use_container_width=True)

st.divider()

# --- PROCESSING LOGIC ---
lines = []

if upload_file is not None:
    fasta_data = upload_file.read().decode("utf-8")
    lines = fasta_data.split("\n")
elif pasted_seq.strip():
    lines = pasted_seq.strip().split("\n")

if not lines:
    if submit_button:
        st.warning("Please upload fasta file or paste a valid sequence first before runing the anaysis.")
        
    st.markdown("""
    ### Welcome to BioAutomate!
    Please **provide sequence data above to analyze :**

    1. 📊 **Nucleotide Composition and Exact Counts**
    2. ⚖️ **GC / AT Metrics and Percentages**
    3. 🧩 **Dinucleotide Frequencies** (Pairs like AT, GC, AA)
    4. 🔬 **GC Content Distribution** (Sliding Window throughout the sequence)
    5. 🔀 **Transcription (RNA) and Reverse Complement Generation**
    """)
else:
    # Parse sequence(s)
    sequences = {}
    current_header = ""
    
    # Check if raw text or FASTA format
    is_raw_text = not any(line.strip().startswith(">") for line in lines if line.strip())
    
    if is_raw_text:
        # Treat as a single unnamed sequence
        raw_seq = "".join([line.strip().upper() for line in lines if line.strip()])
        # only keep alphabet characters just in case there are spaces or numbers
        raw_seq = ''.join(filter(str.isalpha, raw_seq))
        if raw_seq:
            sequences["Pasted Sequence"] = raw_seq
    else:
        for line in lines:
            line = line.strip()
            if not line:
                continue
            if line.startswith(">"):
                current_header = line.lstrip(">")
                sequences[current_header] = ""
            elif current_header:
                # remove any whitespace and keep upper case
                clean_line = ''.join(filter(str.isalpha, line.upper()))
                sequences[current_header] += clean_line

    # Validate that sequences are predominantly DNA/RNA
    valid_sequences = {}
    invalid_found = False
    
    for name, seq in sequences.items():
        if len(seq) == 0:
            continue
        # Check canonical bases plus N
        canonical_count = sum(seq.count(base) for base in "ATGCUN")
        # Require 75% valid bases to be considered a nucleotide sequence string
        if canonical_count / len(seq) < 0.75:
            invalid_found = True
        else:
            valid_sequences[name] = seq
            
    sequences = valid_sequences

    if invalid_found and not sequences:
        st.error("❌ The text provided does not appear to be a valid nucleotide sequence. Please make sure it predominantly contains standard DNA/RNA bases (A, T, G, C, U, N).")
    elif invalid_found:
        st.warning("⚠️ Notice: Some uploaded sequences were skipped because they contained too many non-nucleotide characters (e.g. they might be protein sequences or random text).")
    elif not sequences:
        st.error("❌ No valid sequences found. Please ensure your input is valid DNA/RNA characters or perfectly adheres to FASTA format.")

    if sequences:
        st.success(f"Successfully loaded {len(sequences)} valid sequence(s).")
        
        # Sequence selector in main
        seq_options = ["All Sequences Combined"] + list(sequences.keys())
        selected_seq = st.selectbox("Select a sequence to analyze:", seq_options)

        if selected_seq == "All Sequences Combined":
            analyze_seq = "".join(sequences.values())
            display_name = "All Sequences Combined"
        else:
            analyze_seq = sequences[selected_seq]
            display_name = selected_seq

        seq_len = len(analyze_seq)
        
        if seq_len == 0:
            st.warning("The selected sequence is empty.")
        else:
            st.divider()
            # ---------------------------------------------------------
            # BASIC METRICS
            # ---------------------------------------------------------
            a_count = analyze_seq.count("A")
            t_count = analyze_seq.count("T")
            g_count = analyze_seq.count("G")
            c_count = analyze_seq.count("C")
            u_count = analyze_seq.count("U") # RNA check
            
            # Sum canonical bases
            canonical_count = a_count + t_count + g_count + c_count + u_count
            other_count = seq_len - canonical_count
            gc_content = ((g_count + c_count) / seq_len) * 100 if seq_len > 0 else 0
            
            st.markdown("### 📊 Sequence Highlights")
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Total Length (bp)", f"{seq_len:,}")
            col2.metric("GC Content", f"{gc_content:.2f}%")
            col3.metric("AT/U Content", f"{100 - gc_content:.2f}%")
            if other_count > 0:
                col4.metric("Ambiguous Bases (N)", f"{other_count}")

            # ---------------------------------------------------------
            # NUCLEOTIDE COMPOSITION CHART
            # ---------------------------------------------------------
            st.markdown("### 📈 Nucleotide Breakdown")
            
            nuc_counts = {"A": a_count, "G": g_count, "C": c_count}
            if t_count > 0: nuc_counts["T"] = t_count
            if u_count > 0: nuc_counts["U"] = u_count
            if other_count > 0: nuc_counts["Other (N)"] = other_count
                
            df_nuc = pd.DataFrame(list(nuc_counts.items()), columns=["Nucleotide", "Count"])
            
            c1, c2 = st.columns(2)
            with c1:
                fig_bar = px.bar(
                    df_nuc, x="Nucleotide", y="Count", color="Nucleotide",
                    text="Count", color_discrete_sequence=px.colors.qualitative.Pastel,
                    title="Absolute Counts"
                )
                fig_bar.update_layout(showlegend=False, margin=dict(t=40, b=0, l=0, r=0))
                st.plotly_chart(fig_bar, use_container_width=True)

            with c2:
                fig_pie = px.pie(
                    df_nuc, names="Nucleotide", values="Count", color="Nucleotide",
                    hole=0.4, color_discrete_sequence=px.colors.qualitative.Pastel,
                    title="Proportional Composition"
                )
                fig_pie.update_traces(textposition='inside', textinfo='percent+label')
                fig_pie.update_layout(margin=dict(t=40, b=0, l=0, r=0))
                st.plotly_chart(fig_pie, use_container_width=True)

            # ---------------------------------------------------------
            # ADVANCED: DINUCLEOTIDE FREQUENCIES (K-mer = 2)
            # ---------------------------------------------------------
            st.markdown("### 🧩 Dinucleotide Frequencies")
            dinucleotides = [analyze_seq[i:i+2] for i in range(len(analyze_seq)-1)]
            di_counts = Counter(dinucleotides)
            
            # Filter non-standard bases for cleaner graphs
            standard_bases = {"A", "T", "G", "C", "U"}
            filtered_di = {k: v for k,v in di_counts.items() if set(k).issubset(standard_bases)}
            
            if filtered_di:
                df_di = pd.DataFrame(list(filtered_di.items()), columns=["Dinucleotide", "Frequency"])
                df_di = df_di.sort_values(by="Dinucleotide")
                fig_di = px.bar(
                    df_di, x="Dinucleotide", y="Frequency",
                    color="Dinucleotide", color_discrete_sequence=px.colors.qualitative.Set3,
                )
                fig_di.update_layout(showlegend=False, xaxis_title="Dinucleotide Pair", yaxis_title="Count")
                st.plotly_chart(fig_di, use_container_width=True)
            else:
                st.info("Insufficient valid combinations for Dinucleotide Frequencies.")

            # ---------------------------------------------------------
            # ADVANCED: GC CONTENT SLIDING WINDOW
            # ---------------------------------------------------------
            st.markdown("### 🔬 GC Content Distribution (Sliding Window)")
            st.markdown("A sliding window helps visualize variations in GC concentration across the entire sequence. This can help identify potential gene-rich regions, CpG islands, or horizontal gene transfers.")
            
            window_size = st.slider("Select Window Size (bp):", min_value=10, max_value=max(10, min(seq_len, 2000)), value=min(50, max(10, seq_len//20)))
            
            if seq_len > window_size:
                gc_windows = []
                positions = []
                step_size = max(1, window_size // 5)
                
                for i in range(0, seq_len - window_size + 1, step_size):
                    window_seq = analyze_seq[i:i+window_size]
                    g = window_seq.count("G")
                    c = window_seq.count("C")
                    gc_windows.append(((g + c) / window_size) * 100)
                    positions.append(i)
                
                df_gc_window = pd.DataFrame({"Position": positions, "GC%": gc_windows})
                fig_gc = px.line(
                    df_gc_window, x="Position", y="GC%", 
                    labels={"Position": "Sequence Position Start", "GC%": "GC Content (%)"},
                )
                # Add a median line
                avg_gc = sum(gc_windows) / len(gc_windows)
                fig_gc.add_hline(y=avg_gc, line_dash="dash", line_color="orange", annotation_text=f"Mean GC%: {avg_gc:.1f}%")
                fig_gc.update_layout(margin=dict(t=10, b=0, l=0, r=0))
                st.plotly_chart(fig_gc, use_container_width=True)
            else:
                st.info("Sequence too short for sliding window analysis. Sequence length must exceed window size.")

            # ---------------------------------------------------------
            # TRANSLATION & REVERSE COMPLEMENT
            # ---------------------------------------------------------
            st.markdown("### 🔀 Text Transformations")
            t_col1, t_col2 = st.columns(2)
            
            with t_col1:
                st.write("**Transcribed RNA** (First 1000 bases)")
                rna_seq = analyze_seq.replace("T", "U")
                st.text_area("RNA Sequence", rna_seq[:1000], height=150, disabled=True, label_visibility="collapsed")
                st.download_button(
                    label="📥 Download Full RNA",
                    data=rna_seq,
                    file_name="transcribed_rna.txt",
                    mime="text/plain"
                )
            
            with t_col2:
                st.write("**DNA Reverse Complement** (First 1000 bases)")
                complement_map = str.maketrans("ATGC", "TACG")
                # Using slicing [::-1] to reverse it
                rev_comp_seq = analyze_seq.translate(complement_map)[::-1]
                st.text_area("Reverse Complement", rev_comp_seq[:1000], height=150, disabled=True, label_visibility="collapsed")
                st.download_button(
                    label="📥 Download Full Reverse Complement",
                    data=rev_comp_seq,
                    file_name="reverse_complement.txt",
                    mime="text/plain"
                )
