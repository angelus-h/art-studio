import streamlit as st
import os
import io
import json
import base64
import pandas as pd
import plotly.express as px
from datetime import datetime
from dotenv import load_dotenv
from PIL import Image

# Google GenAI SDK
from google import genai
from google.genai import types

# Környezeti változók betöltése
load_dotenv()

# Lokális Pin History adatbázis fájl
HISTORY_FILE = os.path.join(os.path.dirname(__file__), "pin_history.json")

# Streamlit oldal beállítása
st.set_page_config(
    page_title="POD Pinterest Studio & Analytics",
    page_icon="📌",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Segédfüggvények: Lokális Pin Történet ---

def load_pin_history():
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []
    return []

def save_pin_to_history(pin_record):
    history = load_pin_history()
    history.append(pin_record)
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)

# --- Gemini SEO és Elemző Motor ---

def analyze_mockup_with_gemini(image_data, platform, custom_notes=""):
    """
    A Gemini Flash modellt használja a kép elemzésére és a platform-specifikus
    angol nyelvű SEO cím, leírás és tagek generálására.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        st.error("Missing GEMINI_API_KEY in the .env file!")
        return None

    try:
        client = genai.Client(api_key=api_key)

        # Platform-specifikus instrukciók
        platform_instructions = {
            "Redbubble": "Focus on apparel, gifts, lifestyle accessories, trendy streetwear, stickers, and home decor. Highlight unique independent artist designs and gift ideas.",
            "FineArtAmerica / Pixels": "Focus on high-end wall art, canvas prints, framed fine art, interior design, and gallery-grade aesthetics. Target home decor enthusiasts, collectors, and modern interior spaces.",
            "Art Heroes": "Focus on European wall decor, high-quality prints on acrylic glass, aluminum dibond, canvas, and acoustic art panels. Mention modern living rooms, European style, and premium artistic wall decoration.",
            "Generic / Other": "Focus on art prints, unique aesthetic decor, gifts, and stylish everyday products."
        }

        target_context = platform_instructions.get(platform, platform_instructions["Generic / Other"])

        sys_instruct = f"""
        You are an elite Pinterest SEO expert, copywriter, and Print-on-Demand (POD) marketing strategist.
        Your task is to analyze the uploaded product mock-up image and craft highly engaging, conversion-optimized Pinterest Pin metadata.
        Target Platform context: {target_context}
        
        Guidelines:
        1. Language: ALWAYS in natural, fluent English (international audience).
        2. Title: Punchy, search-optimized, under 100 characters. Include primary aesthetic keywords.
        3. Description: Engaging, story-driven or interior/lifestyle focused, max 450 characters. Seamlessly include 2-3 search intent keywords and a clear Call To Action (e.g. 'Explore the collection via the link!').
        4. Tags/Keywords: 5-8 relevant, high-search-volume hashtags without spaces (e.g. #WallArt #HomeDecor).
        5. Suggested Board: Recommend a natural, aesthetic Pinterest board name (e.g., 'Modern Living Room Ideas', 'Aesthetic Wall Art', 'Urban Streetwear Style').
        """

        prompt = f"""
        Analyze this image carefully. Generate Pinterest Pin metadata tailored for {platform}.
        Additional creator context or focus: {custom_notes if custom_notes else 'None provided.'}

        Return strictly valid JSON with this exact structure:
        {{
          "title": "Keyword-rich Pin Title (under 100 characters)",
          "description": "Engaging description with clear CTA (under 450 characters)",
          "tags": ["tag1", "tag2", "tag3", "tag4", "tag5", "tag6"],
          "suggested_board": "Best fitting Pinterest Board name"
        }}
        """

        image = Image.open(image_data)

        response = client.models.generate_content(
            model='gemini-3.8-flash',
            contents=[prompt, image],
            config=types.GenerateContentConfig(
                system_instruction=sys_instruct,
                response_mime_type="application/json",
                temperature=0.7,
            )
        )

        return json.loads(response.text)

    except Exception as e:
        st.error(f"Error calling Gemini API: {str(e)}")
        return None

def generate_analytics_ai_advice(metrics_df, summary_stats):
    """
    A Gemini segítségével mélyreható növekedési tanácsot ad a feltöltött Pinterest CSV adatok alapján.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return "Please set your GEMINI_API_KEY in the .env file to enable AI advice!"

    try:
        client = genai.Client(api_key=api_key)

        sample_pins = metrics_df.head(10).to_dict(orient="records") if not metrics_df.empty else []

        prompt = f"""
        You are a seasoned Pinterest Growth & POD Strategist.
        Analyze this creator's actual Pinterest performance data:

        Summary Statistics:
        - Total Impressions: {summary_stats.get('total_impressions', 0):,}
        - Total Outbound Clicks (Traffic to shops): {summary_stats.get('total_clicks', 0):,}
        - Total Saves (Repins): {summary_stats.get('total_saves', 0):,}
        - Overall Outbound CTR: {summary_stats.get('ctr', 0):.2f}%

        Top 10 Pin samples / recent trends:
        {json.dumps(sample_pins, indent=2, default=str)}

        Please provide:
        1. Executive Health Check: What is working well and what is the biggest bottleneck (visibility vs. click-through vs. saves)?
        2. Top Performing Angle Analysis: What visual themes, keywords, or product angles are driving the most traffic?
        3. 3-5 Concrete Action Steps for the next 14 days: Actionable, zero-fluff recommendations to increase outbound clicks to their POD stores (Redbubble, FineArtAmerica, Art Heroes).
        """

        response = client.models.generate_content(
            model='gemini-3.8-flash',
            contents=[prompt],
            config=types.GenerateContentConfig(
                temperature=0.7,
            )
        )
        return response.text
    except Exception as e:
        return f"Error generating strategy: {str(e)}"

def parse_pinterest_overview_csv(file_content):
    """
    Kifejezetten a Pinterest hivatalos 'Analytics overview' multi-table CSV formátumát dolgozza fel.
    Szétbontja:
    1. Daily Impressions idősorra
    2. Top Boards táblázatra
    3. Top Pins táblázatra
    """
    lines = file_content.splitlines()
    
    daily_lines = []
    boards_lines = []
    pins_lines = []
    
    current_section = None
    
    for line in lines:
        line_clean = line.strip()
        if not line_clean:
            continue
            
        if line_clean.startswith("Date,Impressions"):
            current_section = "daily"
            daily_lines.append(line_clean)
            continue
        elif "Top Boards" in line_clean:
            current_section = "boards_header"
            continue
        elif current_section == "boards_header" and line_clean.startswith("Pinterest Link"):
            current_section = "boards"
            boards_lines.append(line_clean)
            continue
        elif "Top Pins" in line_clean:
            current_section = "pins_header"
            continue
        elif current_section == "pins_header" and line_clean.startswith("Pinterest Link"):
            current_section = "pins"
            pins_lines.append(line_clean)
            continue
        elif "restricted to data" in line_clean:
            continue
            
        if current_section == "daily":
            # Csak a dátummal kezdődő sorokat vesszük figyelembe
            if line_clean[0].isdigit():
                daily_lines.append(line_clean)
        elif current_section == "boards":
            if line_clean.startswith("http"):
                boards_lines.append(line_clean)
        elif current_section == "pins":
            if line_clean.startswith("http"):
                pins_lines.append(line_clean)

    df_daily = pd.read_csv(io.StringIO("\n".join(daily_lines))) if daily_lines else pd.DataFrame()
    df_boards = pd.read_csv(io.StringIO("\n".join(boards_lines))) if boards_lines else pd.DataFrame()
    df_pins = pd.read_csv(io.StringIO("\n".join(pins_lines))) if pins_lines else pd.DataFrame()

    return df_daily, df_boards, df_pins

def generate_mockup_with_gemini(prompt_text):
    """
    A Google Gemini képgeneráló modelljével készít élethű enteriőr/lifestyle mock-upot.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        st.error("Missing GEMINI_API_KEY in the .env file!")
        return None

    try:
        client = genai.Client(api_key=api_key)
        enhanced_prompt = f"Create a photorealistic interior lifestyle mock-up for Pinterest wall art: {prompt_text}. High-end interior design, realistic ambient lighting, 8k resolution, elegant aesthetics."
        
        response = client.models.generate_content(
            model='gemini-2.5-flash-image',
            contents=enhanced_prompt,
        )

        for part in response.candidates[0].content.parts:
            if hasattr(part, 'inline_data') and part.inline_data:
                return part.inline_data.data
        return None
    except Exception as e:
        st.error(f"Error generating image: {str(e)}")
        return None

st.title("📌 POD Pinterest Studio & Analytics")
st.markdown("Automate your multi-platform POD Pins (Redbubble, FineArtAmerica, Art Heroes) with Gemini AI, and track performance with zero external fees.")

tab_mockup, tab_creator, tab_history, tab_analytics = st.tabs([
    "🎨 AI Mock-up Studio (Gemini)",
    "✨ Pin Creator & Studio",
    "📚 Published Pin History",
    "📊 Pinterest Analytics & AI Advisor"
])

# ==========================================
# 0. TAB: AI MOCK-UP STUDIO (GEMINI)
# ==========================================
with tab_mockup:
    st.subheader("🎨 Lifestyle & Interior Mock-up Generator (Gemini Image)")
    st.markdown("Describe the room or lifestyle setting you want for your wall art (e.g. *'A modern dark academia living room with leather armchairs and a framed canvas above the fireplace'*).")

    mockup_prompt = st.text_area(
        "Enter lifestyle scene description:",
        value="A luxury modern living room with a large, beautifully framed canvas wall art hanging above a sofa. Soft warm ambient lighting, elegant interior decor, 8k resolution.",
        height=100
    )

    if st.button("🖼️ Generate Mock-up Image (Gemini Flash Image)", type="primary"):
        with st.spinner("Gemini is painting your photorealistic interior mock-up... (takes ~5-10 seconds)"):
            img_data = generate_mockup_with_gemini(mockup_prompt)
            if img_data:
                st.success("Mock-up successfully generated!")
                st.image(img_data, caption="Generated Lifestyle Mock-up", use_container_width=True)
                st.download_button(
                    label="💾 Download Mock-up",
                    data=img_data,
                    file_name=f"mockup_{int(datetime.now().timestamp())}.png",
                    mime="image/png"
                )

# ==========================================
# 1. TAB: PIN CREATOR & STUDIO
# ==========================================
with tab_creator:
    col_input, col_output = st.columns([1, 1], gap="large")

    with col_input:
        st.subheader("1. Design & Platform Configuration")
        
        uploaded_file = st.file_uploader("Upload Product Mock-up Image", type=['png', 'jpg', 'jpeg', 'webp'])
        
        platform_choice = st.selectbox(
            "🎯 Target POD Platform",
            [
                "FineArtAmerica / Pixels",
                "Redbubble",
                "Art Heroes",
                "Generic / Other"
            ],
            help="Select where this Pin will direct buyers. The SEO copy and tone will automatically adjust."
        )

        # Default shop/product link template
        default_links = {
            "FineArtAmerica / Pixels": "https://miklos.pixels.com/",
            "Redbubble": "https://www.redbubble.com/people/AngelusH/shop",
            "Art Heroes": "https://www.artheroes.com/",
            "Generic / Other": ""
        }
        
        dest_link = st.text_input(
            "🔗 Destination Link (Specific Product or Shop URL)",
            value=default_links.get(platform_choice, ""),
            placeholder="https://..."
        )

        custom_notes = st.text_input(
            "💡 Additional Details / Keywords (Optional)",
            placeholder="e.g. 'Cyberpunk sunset cat, oil painting style, living room canvas'"
        )

        if uploaded_file is not None:
            st.image(uploaded_file, caption="Preview Image", width=320)
            
            if st.button("✨ Generate SEO Metadata (Gemini Flash)", type="primary", use_container_width=True):
                with st.spinner("Gemini is analyzing visual elements and crafting high-CTR metadata..."):
                    uploaded_file.seek(0)
                    metadata = analyze_mockup_with_gemini(uploaded_file, platform_choice, custom_notes)
                    if metadata:
                        st.session_state.seo_title = metadata.get("title", "")
                        st.session_state.seo_desc = metadata.get("description", "")
                        st.session_state.suggested_board = metadata.get("suggested_board", "")
                        tags = metadata.get("tags", [])
                        st.session_state.seo_tags = " ".join([f"#{t.strip('#')}" for t in tags])
                        st.session_state.generated = True
                        st.success("SEO Metadata generated!")

    with col_output:
        st.subheader("2. Review, Copy & Direct Publish")
        
        if "generated" not in st.session_state:
            st.session_state.generated = False
            st.session_state.seo_title = ""
            st.session_state.seo_desc = ""
            st.session_state.seo_tags = ""
            st.session_state.suggested_board = ""

        if st.session_state.generated:
            with st.container(border=True):
                st.markdown(f"**Target:** `{platform_choice}` | **Suggested Board:** `{st.session_state.suggested_board}`")
                
                final_title = st.text_input("Pin Title (Max 100 chars)", value=st.session_state.seo_title, max_chars=100)
                
                combined_desc = f"{st.session_state.seo_desc}\n\n{st.session_state.seo_tags}"
                final_desc = st.text_area("Pin Description & Hashtags (Max 500 chars)", value=combined_desc, height=180)

                st.markdown("#### ⚡ 1-Click Copy Fields")
                c1, c2 = st.columns(2)
                with c1:
                    st.text("Click to copy Title:")
                    st.code(final_title, language="text")
                with c2:
                    st.text("Click to copy Destination Link:")
                    st.code(dest_link, language="text")

                st.text("Click to copy Full Description & Tags:")
                st.code(final_desc, language="text")

                st.divider()

                col_actions_1, col_actions_2 = st.columns(2)
                with col_actions_1:
                    # Letöltés gomb a képhez, hogy kéznél legyen
                    uploaded_file.seek(0)
                    st.download_button(
                        label="💾 Download Mock-up for Upload",
                        data=uploaded_file.read(),
                        file_name=f"pin_{platform_choice.split()[0].lower()}_{int(datetime.now().timestamp())}.jpg",
                        mime="image/jpeg",
                        use_container_width=True
                    )
                with col_actions_2:
                    # Közvetlen link a Pinterest webes Pin Creatorjához
                    st.link_button(
                        label="🚀 Open Pinterest Pin Creator",
                        url="https://www.pinterest.com/pin-creation-tool/",
                        type="primary",
                        use_container_width=True
                    )

                st.divider()

                # Mentés lokális előzménybe
                if st.button("✅ Mark as Published & Save to History", use_container_width=True):
                    record = {
                        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "platform": platform_choice,
                        "title": final_title,
                        "description": final_desc,
                        "link": dest_link,
                        "board": st.session_state.suggested_board
                    }
                    save_pin_to_history(record)
                    st.success("Successfully logged into your local Pin History! 🎉")
                    st.balloons()
        else:
            st.info("Upload an image on the left and click **'Generate SEO Metadata'** to create your Pin content.")

# ==========================================
# 2. TAB: PUBLISHED PIN HISTORY
# ==========================================
with tab_history:
    st.subheader("📚 Local Pin Publishing Log")
    st.markdown("Keep track of all the Pins you created and published across your POD platforms.")

    history_data = load_pin_history()
    if history_data:
        df_history = pd.DataFrame(history_data)
        st.dataframe(df_history, use_container_width=True)

        # Export lehetőség CSV-be
        csv_history = df_history.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Export History to CSV",
            data=csv_history,
            file_name=f"pod_pins_history_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )
    else:
        st.info("No Pins recorded yet. Once you publish a Pin in the Creator tab and click 'Mark as Published', it will appear here.")

# ==========================================
# 3. TAB: PINTEREST ANALYTICS & AI ADVISOR
# ==========================================
with tab_analytics:
    st.subheader("📊 Pinterest Business Analytics (Zero Cost CSV Import)")
    st.markdown("""
    Import your official Pinterest Analytics export CSV directly from [Pinterest Analytics](https://www.pinterest.com/analytics/).
    No API tokens or paid subscriptions required!
    """)

    csv_file = st.file_uploader("Drop your Pinterest Analytics Export CSV here", type=['csv'])

    if csv_file is not None:
        try:
            content_str = csv_file.getvalue().decode("utf-8", errors="replace")
            
            # Próbáljuk a több-táblás Pinterest Overview formátumot
            df_daily, df_boards, df_pins = parse_pinterest_overview_csv(content_str)
            
            if not df_daily.empty:
                st.success("Successfully detected official Pinterest Analytics Overview export!")
                
                # Statisztikák kiszámítása
                total_imp = int(df_daily["Impressions"].sum()) if "Impressions" in df_daily.columns else 0
                total_clicks = int(df_boards["Outbound clicks"].sum()) if not df_boards.empty and "Outbound clicks" in df_boards.columns else 0
                total_pin_clicks = int(df_boards["Pin clicks"].sum()) if not df_boards.empty and "Pin clicks" in df_boards.columns else 0
                total_saves = int(df_boards["Saves"].sum()) if not df_boards.empty and "Saves" in df_boards.columns else 0
                
                stat_c1, stat_c2, stat_c3, stat_c4 = st.columns(4)
                with stat_c1:
                    st.metric("👁️ Total Impressions", f"{total_imp:,}")
                with stat_c2:
                    st.metric("🖱️ Pin Clicks", f"{total_pin_clicks:,}")
                with stat_c3:
                    st.metric("🔗 Outbound Clicks (Shop)", f"{total_clicks:,}")
                with stat_c4:
                    st.metric("💾 Total Saves", f"{total_saves:,}")
                
                st.divider()
                
                # Napi idősor grafikon
                st.markdown("### 📈 Daily Impressions Trend")
                df_daily["Date"] = pd.to_datetime(df_daily["Date"])
                fig = px.line(
                    df_daily,
                    x="Date",
                    y="Impressions",
                    title="Daily Impressions (Last 30 Days)",
                    markers=True
                )
                st.plotly_chart(fig, use_container_width=True)
                
                # Top Boards & Top Pins oszlopok
                col_b, col_p = st.columns(2)
                with col_b:
                    st.markdown("### 📌 Top Performing Boards")
                    if not df_boards.empty:
                        st.dataframe(df_boards, use_container_width=True)
                    else:
                        st.info("No board metrics in this period.")
                        
                with col_p:
                    st.markdown("### 🖼️ Top Pins")
                    if not df_pins.empty:
                        st.dataframe(df_pins, use_container_width=True)
                    else:
                        st.info("No pin metrics in this period.")
                        
                st.divider()
                
                # AI Tanácsadó rész
                st.markdown("### 🤖 Gemini AI Growth Advisor")
                st.markdown("Let Gemini analyze your real performance numbers and provide targeted recommendations for your POD shop.")

                if st.button("🧠 Analyze Data & Generate Growth Strategy", type="primary"):
                    summary_stats = {
                        "total_impressions": total_imp,
                        "total_clicks": total_clicks,
                        "total_saves": total_saves,
                        "ctr": (total_clicks / total_imp * 100) if total_imp > 0 else 0.0
                    }
                    with st.spinner("Gemini is examining your metrics and identifying growth opportunities..."):
                        advice = generate_analytics_ai_advice(df_boards, summary_stats)
                        st.container(border=True).markdown(advice)

            else:
                # Fallback: standard lapos CSV
                df_analytics = pd.read_csv(io.StringIO(content_str))
                st.dataframe(df_analytics, use_container_width=True)

        except Exception as e:
            st.error(f"Error parsing CSV file: {str(e)}")
    else:
        st.info("💡 To view analytics: Log into your Pinterest Business account -> Analytics -> Overview -> Export CSV, then drop the file here.")
