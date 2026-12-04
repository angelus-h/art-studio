# POD Pinterest Automator

Egy Python (Streamlit) alapú automatizációs eszköz, amely összeköti a Print-on-Demand (POD) boltokat (pl. RedBubble, Pixels, Art Heroes) a Pinteresttel. 
Célja: egyedi mock-upok generálása AI segítségével (DALL-E 3), és automatikus Pin publikálás SEO-optimalizált (Gemini Vision) szövegekkel, a Pinterest API-n keresztül.

## Munkafolyamat (Workflow)
1. **Mock-up Generálás (DALL-E 3):** A felhasználó egy prompt segítségével életképszerű mock-upot készít a dizájnjával (pl. poszter a falon, póló az utcán).
2. **SEO és Tartalom Generálás (Gemini 2.5 Flash):** A kész mock-up képet a Gemini megvizsgálja, és generál hozzá egy Pinterestre optimalizált címet, leírást és hashtageket.
3. **Ellenőrzés és Publikálás (Streamlit UI):** A felhasználó megadja a POD termék linkjét (Redbubble, Pixels stb.), majd a "Publish to Pinterest" gombra kattintva feltölti.
4. **Analitika:** A Streamlit felületen visszanézhető a Pin-ek teljesítménye, és az AI tanácsadó fül stratégiai javaslatokat ad.

## Használat
A konfiguráció a `.env` fájlban történik.
Helyi futtatás: `streamlit run app.py`
