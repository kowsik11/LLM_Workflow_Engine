from __future__ import annotations

import streamlit as st

from lwe import __version__


def main() -> None:
    st.set_page_config(page_title="LWE++ Console", layout="wide")
    st.title("LWE++ Workflow Console")
    st.caption(f"Version {__version__}")
    st.info("UI implementation is forthcoming.")


if __name__ == "__main__":
    main()
