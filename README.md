# 🎨 AngelusH Art Studio

An intelligent artist studio and portfolio management application built with **Streamlit**, **Google Gemini AI**, and the **Pinterest API v5**.

Developed by **Miklos Greczi (AngelusH)** for independent fine art photography curation, automated lifestyle mock-up generation, and analytics tracking across claimed artist portfolios.

---

## 🌟 Overview

Designed specifically for personal studio workflows, this tool assists in curating fine art photography, creating photorealistic lifestyle mock-ups, and organizing organic visual marketing:
- **Personal Verified Portfolio:** [https://angelus-h.github.io/](https://angelus-h.github.io/)
- **Fine Art Marketplaces:** Fine Art America / Pixels, Art Heroes
- **Privacy Policy:** [https://angelus-h.github.io/privacy/](https://angelus-h.github.io/privacy/)

---

## ✨ Features

### 1. 🖼️ AI Vision & SEO Pin Creator
- **Multimodal Artwork Analysis:** Analyzes original photography and art compositions using Google Gemini Flash models.
- **Search-Optimized Copywriting:** Automatically generates keyword-rich titles, storytelling descriptions with clear Call-to-Actions (CTAs), targeted hashtags, and recommended Pinterest board categories.
- **1-Click Creator Studio Integration:** Generates direct, pre-filled deep links into the native Pinterest Creator Studio for seamless, compliant content curation.

### 2. 🛋️ Photorealistic Interior Mock-up Studio
- **Image-to-Image Placement:** Takes original high-resolution artworks and places them inside luxury Scandinavian, Minimalist, Japandi, or Dark Academia interior scenes as framed wall art prints.
- **High-Resolution Output:** Generates lifestyle previews tailored for interior design enthusiasts and collectors.

### 3. 📊 Deep Analytics & AI Advisor
- **Multi-Section CSV Parser:** Ingests official Pinterest Analytics Overview exports (Daily Trends, Top Boards, Top Pins).
- **Performance Tracking:** Evaluates impressions, saves (pin clicks), outbound clicks, and engagement rates.
- **AI Growth Insights:** Analyzes real performance data to suggest optimal pin timing and board themes.

---

## 🛠️ Installation & Setup

### 1. Prerequisites
- Python 3.10+
- A Google Gemini API Key ([Google AI Studio](https://aistudio.google.com/))
- (Optional) Pinterest Developer Access Token ([Pinterest Developers](https://developers.pinterest.com/))

### 2. Quickstart
```bash
git clone https://github.com/angelus-h/art-studio.git
cd art-studio
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Environment Configuration
Copy `.env.example` to `.env` and fill in your keys:
```bash
cp .env.example .env
```

### 4. Run the Studio App
```bash
streamlit run app.py
```

---

## 🔒 Privacy & Compliance

- **Pinterest API Integration:** This application connects to the Pinterest API strictly for personal account curation and performance monitoring under authorized developer credentials.
- **Independent Application:** *AngelusH Art Studio* is an independent internal tool and is **not affiliated with, endorsed by, or sponsored by Pinterest, Inc.**
- **No Data Sharing:** Pinterest data, metrics, and content are never sold, licensed, or redistributed to third parties.
- Full details are available in the [Official Privacy Policy](https://angelus-h.github.io/privacy/).

---

## 📄 License
Personal Project — Copyright © 2026 Miklos Greczi (AngelusH). All rights reserved.
