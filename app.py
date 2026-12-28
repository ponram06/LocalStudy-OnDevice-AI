import os
from pathlib import Path
import streamlit as st
from assistant import Assistant, ROOT

st.set_page_config(page_title="LocalStudy",page_icon="📘",layout="centered")
st.markdown("""<style>
header {visibility:hidden}
.block-container{padding-top:3rem;max-width:880px}
.stApp{background:#f1f6f6;color:#102e40}
.banner{padding:28px 34px;background:linear-gradient(115deg,#082836,#134d54);border-radius:18px;color:white;margin-bottom:8px}
.tag{color:#81ead1;font-size:12px;font-weight:700;letter-spacing:2px}
.banner h1{color:white;font-size:38px;padding:10px 0}
div[data-testid=stVerticalBlockBorderWrapper]{background:white}
</style><div class="banner"><div class="tag">LOCALSTUDY &nbsp; / &nbsp; ON DEVICE</div>
<h1>Ask the syllabus</h1>IKGPTU &nbsp; · &nbsp; B.Tech AI and Data Science &nbsp; / &nbsp; 73 pages</div>""",unsafe_allow_html=True)
@st.cache_resource
def load():
    return Assistant(Path(os.getenv("LOCALSTUDY_MODEL", ROOT/"models/qwen")),ROOT/"curriculum.pdf")

with st.form("query"):
    q=st.text_input("Curriculum question",placeholder="How many credits does Project-II carry?",max_chars=350)
    submit=st.form_submit_button("Find evidence",type="primary")
if submit and q.strip():
    with st.spinner("Checking passages on this computer…"):
        answer,hits=load().answer(q)
    if hits:
        with st.container(border=True):
            st.markdown("**Selected evidence**")
            st.write(answer)
            st.caption("Check the PDF page before relying on this result. Table rows are reformatted.")
        with st.expander("Compare candidate passages"):
            for p,s,_ in hits:
                st.write(f"Page {p}  •  {s}")
    else:
        st.warning("Insufficient evidence. Try a course code or a phrase from the syllabus.")
st.caption("Qwen2.5 0.5B  /  CPU inference  •  No cloud model  •  Public syllabus, 2020 batch onwards")

