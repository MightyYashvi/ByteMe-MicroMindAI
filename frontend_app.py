import streamlit as st
import requests
import datetime

# [MODIFIED] Page config sets the wide layout to accommodate newspaper columns
st.set_page_config(layout="wide", page_title="MacroMind Times")

# [ADDED] Comprehensive newspaper CSS overriding default Streamlit styles
st.markdown("""
    <style>
    /* [ADDED] Off-white 'newsprint' background and strict black text for the whole app */
    .stApp {
        background-color: #fdfbf7;
        color: #111;
    }
    
    /* [MODIFIED] Masthead upgraded with thick double borders and tight letter spacing */
    .newspaper-title { 
        font-family: 'Playfair Display', 'Times New Roman', serif; 
        font-size: 72px; 
        font-weight: 900; 
        text-align: center; 
        text-transform: uppercase;
        border-top: 6px double #111;
        border-bottom: 6px double #111; 
        padding: 20px 0;
        margin-bottom: 5px; 
        letter-spacing: 2px;
    }
    
    /* [ADDED] Sub-masthead for the date and fictional edition details */
    .sub-masthead {
        text-align: center;
        font-family: 'Courier New', Courier, monospace;
        font-size: 14px;
        border-bottom: 1px solid #111;
        padding-bottom: 10px;
        margin-bottom: 30px;
        text-transform: uppercase;
    }

    /* [MODIFIED] Headline styling for the main event to mimic a front-page lead */
    .headline { 
        font-family: 'Playfair Display', 'Georgia', serif; 
        font-size: 46px; 
        font-weight: bold; 
        line-height: 1.1;
        padding-bottom: 15px; 
        text-align: center;
    }
    
    /* [MODIFIED] Editorial columns with side borders and justified text for newspaper feel */
    .editorial-col { 
        font-family: 'Merriweather', 'Georgia', serif; 
        font-size: 16px;
        line-height: 1.6;
        border-right: 1px solid #333; 
        padding-right: 20px; 
        text-align: justify;
    }
    .editorial-col:last-child { border-right: none; }
    
    /* [ADDED] Classic drop cap for the first letter of the editorial text paragraphs */
    .editorial-col p::first-letter {
        font-size: 3.5em;
        font-weight: bold;
        float: left;
        line-height: 0.65;
        margin-top: 0.1em;
        margin-right: 0.05em;
        margin-bottom: 0em;
        font-family: 'Playfair Display', 'Times New Roman', serif;
    }
    
    /* [ADDED] Styling for the quantitative ticker to look like a printed index box */
    .ticker-box {
        border: 2px solid #111;
        padding: 10px;
        text-align: center;
        font-family: 'Courier New', Courier, monospace;
        font-weight: bold;
        background-color: #fff;
        margin-bottom: 20px;
    }
    </style>
""", unsafe_allow_html=True)

# [ADDED] Dynamic date for the sub-masthead
current_date = datetime.datetime.now().strftime("%A, %B %d, %Y")

# [MODIFIED] Injecting the title and the new sub-masthead
st.markdown("<div class='newspaper-title'>THE MACROMIND TIMES</div>", unsafe_allow_html=True)
st.markdown(f"<div class='sub-masthead'>LATE CITY EDITION | {current_date} | VOL. I... No. 1</div>", unsafe_allow_html=True)


# Button to trigger the backend pipeline
if st.button("📥 Fetch Latest Wire"):
    with st.spinner("Typesetting the latest market data..."):
        try:
            # --- 3. BACKEND INTEGRATION ---
            # Calls your FastAPI server running on port 8000
            response = requests.get("http://localhost:8000/api/analyze-latest-news")
            data = response.json()
            
            # --- 4. LAYOUT COMPONENTS ---
            # [ADDED] Use the ticker-box class for quantitative scores
            st.markdown(f"<div class='ticker-box'>HEAT INDEX: {data['metrics']['heat_index']} | DISRUPTION: {data['metrics']['disruption_score']}</div>", unsafe_allow_html=True)

            # [MODIFIED] Use the headline class
            st.markdown(f"<div class='headline'>{data['event_text']}</div>", unsafe_allow_html=True)
            st.divider()
            
            # Display Opinion Section (Debate Room)
            st.subheader("Editorial Perspectives")
            col1, col2, col3 = st.columns(3)
            
            # [MODIFIED] Wrap the agent arguments in <p> tags inside the editorial-col div to trigger the drop cap CSS
            with col1:
                st.markdown(f"<div class='editorial-col'><b>The Bull Perspective</b><p>{data['debate_room']['bull_argument']}</p></div>", unsafe_allow_html=True)
            with col2:
                st.markdown(f"<div class='editorial-col'><b>The Bear Perspective</b><p>{data['debate_room']['bear_argument']}</p></div>", unsafe_allow_html=True)
            with col3:
                # Extract only the 'risk' string from each risk implication dictionary
                risk_strings = [risk_item['risk'] for risk_item in data['debate_room']['risk_implications']]
                st.markdown(f"<div class='editorial-col'><b>🛡️ Risk Strategy</b><br><br>" + " | ".join(risk_strings) + "</div>", unsafe_allow_html=True)
            
            st.divider()
            
            # Display Domino Graph
            st.subheader("Contagion Map")
            chain_text = " ➔ ".join(data['domino_chain'])
            st.info(chain_text) # Simple text-based representation for the prototype

        except Exception as e:
            st.error(f"Failed to reach the news desk (Backend Error): {e}")