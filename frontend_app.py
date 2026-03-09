import streamlit as st
import requests
import datetime
import pandas as pd # Import pandas for bar chart data
import folium
from geopy.geocoders import Nominatim
from streamlit_folium import st_folium
import altair as alt

# [MODIFIED] Page config sets the wide layout to accommodate newspaper columns
st.set_page_config(layout="wide", page_title="MacroMind Times")

# Initialize Nominatim geocoder
geolocator = Nominatim(user_agent="macromind_app")

# [ADDED] Improved geocoding logic with continent/region handling to avoid 'Copenhagen' issue
@st.cache_data
def get_lat_lon(location_name):
    # Mapping broad regions to representative coordinates to avoid geocoding noise
    region_map = {
        "EUROPE": (48.8566, 2.3522),  # Paris (Central)
        "CHINA": (35.8617, 104.1954), # Central China
        "USA": (37.0902, -95.7129),   # Central USA
        "MIDDLE EAST": (29.2985, 42.5510), # Middle East (Saudi)
        "AFRICA": (8.7832, 34.5085),
        "SOUTH AMERICA": (-15.7801, -47.9292), # Brasília
        "ASIA": (34.0479, 100.6197),
        "GLOBAL": None, # Skip global from map to avoid random centering
        "WORLD": None
    }
    
    clean_name = location_name.upper().strip()
    if "GLOBAL" in clean_name or "WORLD" in clean_name:
        return None, None
        
    if clean_name in region_map:
        return region_map[clean_name]
        
    try:
        # For other names, try a direct geocode
        geocode_location = geolocator.geocode(location_name, timeout=10)
        if geocode_location:
            return geocode_location.latitude, geocode_location.longitude
    except Exception as e:
        st.warning(f"Could not geocode location '{location_name}': {e}")
    return None, None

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

# Initialize session state for news data
if 'all_news' not in st.session_state:
    st.session_state.all_news = None
if 'selected_story' not in st.session_state:
    st.session_state.selected_story = None
if 'deep_analysis' not in st.session_state:
    st.session_state.deep_analysis = None

# Button to trigger the backend pipeline
if st.button("📥 Fetch Latest Wire"):
    with st.spinner("Typesetting the latest market data..."):
        try:
            # --- 3. BACKEND INTEGRATION ---
            # Calls your FastAPI server running on port 8000
            response = requests.get("http://localhost:8000/api/analyze-latest-news")
            st.session_state.all_news = response.json()
            if st.session_state.all_news:
                # Select the top one by default
                st.session_state.selected_story = st.session_state.all_news[0]
                # Trigger deep analysis for the top story
                with st.spinner("Analyzing the lead story..."):
                    deep_res = requests.post("http://localhost:8000/api/analyze-story", json={
                        "headline": st.session_state.selected_story["headline"],
                        "summary": st.session_state.selected_story["summary"]
                    })
                    st.session_state.deep_analysis = deep_res.json()
        except Exception as e:
            st.error(f"Failed to reach the news desk (Backend Error): {e}")

if st.session_state.all_news:
    # Display all headlines at the top
    st.markdown("<div class='headline' style='font-size: 24px; text-align: left; border-bottom: 2px solid #111; margin-bottom: 10px;'>FRONT PAGE HEADLINES</div>", unsafe_allow_html=True)
    
    # Create a list of headlines with their alert levels
    cols = st.columns(len(st.session_state.all_news))
    for i, news in enumerate(st.session_state.all_news):
        with cols[i]:
            alert = news["metrics"]["alert_level"].upper()
            color = "#FF4B4B" if alert == "CRITICAL" else "#FF914D" if alert == "PRIORITY" else "#FFC107" if alert == "HOT" else "#4CAF50"
            st.markdown(f"<div style='border: 1px solid #ddd; padding: 10px; height: 150px; overflow: hidden;'><b>[{alert}]</b><br>{news['headline']}</div>", unsafe_allow_html=True)
            if st.button(f"Read Deep Analysis", key=f"btn_{i}"):
                st.session_state.selected_story = news
                with st.spinner(f"Analyzing: {news['headline']}..."):
                    deep_res = requests.post("http://localhost:8000/api/analyze-story", json={
                        "headline": news["headline"],
                        "summary": news["summary"]
                    })
                    st.session_state.deep_analysis = deep_res.json()
                st.rerun()

    if st.session_state.selected_story and st.session_state.deep_analysis:
        data = st.session_state.selected_story
        deep_data = st.session_state.deep_analysis
        
        st.divider()
        
        # --- 4. LAYOUT COMPONENTS ---
        # Display Heat Index, Disruption Score, and Alert Level
        metrics_col1, metrics_col2, metrics_col3 = st.columns(3)
        with metrics_col1:
            st.metric(label="Heat Index", value=f"{data['metrics']['heat_index']:.2f}")
        with metrics_col2:
            st.metric(label="Disruption Score", value=f"{data['metrics']['disruption_score']:.2f}")
        with metrics_col3:
            alert_level = data['metrics']['alert_level']
            if alert_level == "critical":
                st.error(f"Alert Level: {alert_level.upper()}")
            elif alert_level == "priority":
                st.warning(f"Alert Level: {alert_level.upper()}")
            elif alert_level == "hot":
                st.info(f"Alert Level: {alert_level.upper()}")
            else:
                st.success(f"Alert Level: {alert_level.upper()}")

        # [MODIFIED] Use the headline class
        st.markdown(f"<div class='headline'>{data['headline']}</div>", unsafe_allow_html=True)
        st.divider()

        # [MODIFIED] Using a styled div for consistent newspaper headers
        st.markdown("<div class='headline' style='font-size: 32px; text-align: left; border-bottom: 2px solid #111; margin-bottom: 20px;'>🌎 GLOBAL MACRO EVENTS MAP</div>", unsafe_allow_html=True)
        if deep_data.get('global_macro_events'):
            # [MODIFIED] Tiles set to 'CartoDB Voyager' for more vibrant/accessible visualization
            # Also adjusted center and zoom for a more 'Global' view and prevent wrap
            m = folium.Map(location=[25, 10], zoom_start=2, control_scale=True, tiles=None, min_zoom=2, max_bounds=True)
            folium.TileLayer('https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png', 
                             attr='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>',
                             no_wrap=True).add_to(m)
            
            for event_data in deep_data['global_macro_events']:
                location_name = event_data['location']
                event_description = event_data['event']
                chain_reaction = event_data.get('chain_reaction', [])
                
                try:
                    lat, lon = get_lat_lon(location_name)
                    if lat is not None and lon is not None:
                        
                        # Create popup content with chain reaction
                        popup_html = f"""
                        <div style="font-family: 'Merriweather', serif; color: #111; width: 250px;">
                            <h4 style="margin: 0; border-bottom: 1px solid #333;">{location_name}</h4>
                            <p><b>Event:</b> {event_description}</p>
                            {'<b>Macro Chain Reaction:</b><br>' + ' ➔ '.join(chain_reaction) if chain_reaction else ''}
                        </div>
                        """
                        
                        # Layered markers for "glowing node" effect
                        folium.CircleMarker(
                            location=[lat, lon],
                            radius=15,
                            color='#FF4B4B',
                            fill=True,
                            fill_color='#FF4B4B',
                            fill_opacity=0.4,
                            stroke=False
                        ).add_to(m)
                        
                        folium.CircleMarker(
                            location=[lat, lon],
                            radius=6,
                            color='#FF4B4B',
                            fill=True,
                            fill_color='#FF4B4B',
                            fill_opacity=1.0,
                            popup=folium.Popup(popup_html, max_width=300),
                            tooltip=f"{location_name}: {event_description}"
                        ).add_to(m)
                        
                except Exception as e:
                    st.warning(f"Error rendering marker for '{location_name}': {e}")
            
            # [MODIFIED] use_container_width=True to fix the black block issue
            st_folium(m, use_container_width=True, height=500, key="macro_map")
        else:
            st.info("No global macro events identified for this story.")
        
        st.divider()
        
        # [MODIFIED] Styled header for Editorial Perspectives
        st.markdown("<div class='headline' style='font-size: 32px; text-align: left; border-bottom: 2px solid #111; margin-bottom: 20px;'>EDITORIAL PERSPECTIVES</div>", unsafe_allow_html=True)
        col1, col2, col3 = st.columns([1, 1, 1])
        
        # [MODIFIED] Wrap the agent arguments in <p> tags inside the editorial-col div to trigger the drop cap CSS
        with col1:
            st.markdown(f"<div class='editorial-col'><b>The Bull Perspective</b><p>{deep_data['debate_room']['bull_argument']}</p></div>", unsafe_allow_html=True)
        with col2:
            st.markdown(f"<div class='editorial-col'><b>The Bear Perspective</b><p>{deep_data['debate_room']['bear_argument']}</p></div>", unsafe_allow_html=True)
        with col3:
            st.markdown(f"<div class='editorial-col' style='border-right: none;'><b>🛡️ Risk Strategy</b></div>", unsafe_allow_html=True)
            # [MODIFIED] Using Altair with transparent background and better label handling
            if deep_data['debate_room']['risk_implications']:
                df_risks = pd.DataFrame(deep_data['debate_room']['risk_implications'])
                
                # Altair chart for better aesthetics
                chart = alt.Chart(df_risks).mark_bar(color='#FF4B4B', cornerRadiusEnd=5).encode(
                    x=alt.X('severity:Q', axis=None),
                    y=alt.Y('risk:N', sort='-x', axis=alt.Axis(
                        labelLimit=300, 
                        labelFontSize=11, 
                        labelFont='Courier New',
                        labelAngle=0,
                        title=None,
                        labelColor='#111'
                    )),
                    tooltip=['risk', 'severity']
                ).properties(
                    height=300,
                    background='transparent'
                ).configure_view(
                    strokeWidth=0
                ).configure_axis(
                    labelColor='#111',
                    titleColor='#111'
                )
                
                st.altair_chart(chart, use_container_width=True)
            else:
                st.write("No specific risk implications identified.")
        
        st.divider()
        
        # Display Domino Graph
        st.subheader("Contagion Map")
        if deep_data.get('global_macro_events'):
            for event_data in deep_data['global_macro_events']:
                if event_data.get('chain_reaction'):
                    chain_text = " ➔ ".join(event_data['chain_reaction'])
                    st.write(f"**{event_data['location']} ({event_data['event']}):**")
                    st.info(chain_text)
        else:
            st.info("No specific contagion chains identified.")
