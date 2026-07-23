import json
import os

import httpx
import streamlit as st


st.set_page_config(
    page_title="Smart Document Router",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)

DEFAULT_API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")


def inject_styles() -> None:
    st.markdown(
        """
        <style>
            .stApp {
                background: radial-gradient(circle at top, #121826 0%, #0b1020 55%, #060913 100%);
                color: #f4f7fb;
            }
            .hero {
                padding: 0.4rem 0 1rem 0;
            }
            .title {
                font-size: 2.7rem;
                font-weight: 800;
                margin: 0;
                background: linear-gradient(90deg, #7dd3fc 0%, #c084fc 50%, #f9a8d4 100%);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
            }
            .subtitle {
                color: #a8b3cf;
                margin-top: 0.35rem;
                font-size: 1rem;
            }
            .panel {
                background: rgba(255,255,255,0.04);
                border: 1px solid rgba(255,255,255,0.08);
                border-radius: 18px;
                padding: 1rem 1.1rem;
                box-shadow: 0 12px 30px rgba(0,0,0,0.22);
                backdrop-filter: blur(12px);
            }
            .metric {
                background: rgba(255,255,255,0.04);
                border: 1px solid rgba(255,255,255,0.08);
                border-radius: 16px;
                padding: 1rem;
                height: 100%;
            }
            .metric-label {
                color: #9fb0d1;
                font-size: 0.78rem;
                text-transform: uppercase;
                letter-spacing: 0.06em;
            }
            .metric-value {
                font-size: 1.55rem;
                font-weight: 800;
                color: white;
                margin-top: 0.25rem;
            }
            .stButton > button {
                border-radius: 12px !important;
                border: 0 !important;
                background: linear-gradient(90deg, #38bdf8 0%, #8b5cf6 100%) !important;
                color: white !important;
                font-weight: 700 !important;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def call_api(api_base_url: str, file_name: str, file_bytes: bytes, content_type: str | None) -> dict:
    with httpx.Client(timeout=180.0) as client:
        response = client.post(
            f"{api_base_url.rstrip('/')}/api/v1/classify",
            files={"file": (file_name, file_bytes, content_type or "application/octet-stream")},
        )
        response.raise_for_status()
        return response.json()


inject_styles()

st.markdown(
    """
    <div class="hero">
        <div class="title">Smart Document Router</div>
        <div class="subtitle">
            Upload a PDF or text file. The system classifies the document, extracts structured data,
            and shows token usage across both turns.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown("### Backend")
    api_url = st.text_input("API Base URL", value=DEFAULT_API_BASE_URL)
    st.caption("Example: http://localhost:8000")
    st.markdown("---")
    st.caption("Supported document types: Invoice, Receipt, Contract, Report, Other")

col1, col2 = st.columns([2, 1])

with col1:
    uploaded_file = st.file_uploader("Upload document", type=["pdf", "txt"])

with col2:
    st.write("")
    st.write("")
    analyze = st.button("Analyze Document", use_container_width=True)

if analyze:
    if not uploaded_file:
        st.error("Please upload a file first.")
    else:
        try:
            with st.spinner("Running two-turn pipeline..."):
                result = call_api(api_url, uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)

            st.success("Analysis complete.")

            top = st.columns(4)
            with top[0]:
                st.markdown(
                    f'<div class="metric"><div class="metric-label">Document Type</div><div class="metric-value">{result["document_type"]}</div></div>',
                    unsafe_allow_html=True,
                )
            with top[1]:
                st.markdown(
                    f'<div class="metric"><div class="metric-label">Input Tokens</div><div class="metric-value">{result["token_stats"]["total_input_tokens"]}</div></div>',
                    unsafe_allow_html=True,
                )
            with top[2]:
                st.markdown(
                    f'<div class="metric"><div class="metric-label">Output Tokens</div><div class="metric-value">{result["token_stats"]["total_output_tokens"]}</div></div>',
                    unsafe_allow_html=True,
                )
            with top[3]:
                st.markdown(
                    f'<div class="metric"><div class="metric-label">Inference Time</div><div class="metric-value">{result["token_stats"]["total_inference_time_seconds"]:.2f}s</div></div>',
                    unsafe_allow_html=True,
                )

            st.progress(1.0)

            tab1, tab2, tab3 = st.tabs(["Overview", "Structured Data", "Token Stats"])

            with tab1:
                st.markdown("### Classification")
                st.json(result["classification"])
                if result.get("message"):
                    st.warning(result["message"])
                st.markdown("### Status")
                st.write(result["status"])

            with tab2:
                st.markdown("### Extracted JSON")
                st.json(result["extraction"])

                json_bytes = json.dumps(result, indent=2).encode("utf-8")
                st.download_button(
                    "Download JSON Report",
                    data=json_bytes,
                    file_name=f"{uploaded_file.name}_analysis.json",
                    mime="application/json",
                    use_container_width=True,
                )

            with tab3:
                st.markdown("### Turn-by-turn stats")
                st.json(result["token_stats"])

        except Exception as exc:
            st.error(f"Request failed: {exc}")