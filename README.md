# ScrollTech - AI-Powered Tech News Feed

An AI-based web application that transforms tech news into actionable opportunities and insights.

## Features

- **Smart Content Aggregation**: Collects data from 100+ tech sites
- **AI-Powered Analysis**: Uses Mistral API to generate integration possibilities for each news item
- **Instagram-like Feed**: Scroll through tech updates with actionable insights
- **Interactive Learning**: "Start Working On It" buttons that create LLM prompts for chosen opportunities
- **Hourly Updates**: Fresh content every hour
- **Personalized Focus**: Targets specific AI niches and tech areas

## Architecture

- **Backend**: Python with FastAPI
- **Frontend**: React.js
- **AI Processing**: Mistral API
- **Database**: SQLite (development) / PostgreSQL (production)
- **Deployment**: Vercel
- **Scheduling**: GitHub Actions for hourly data collection

## Setup

### Environment Variables

Create a `.env` file in the root directory:

```
MISTRAL_API_KEY=your_mistral_api_key_here
DATABASE_URL=your_database_url
```

### Backend Setup

```bash
cd backend
pip install -r requirements.txt
python -m uvicorn main:app --reload
```

### Frontend Setup

```bash
cd frontend
npm install
npm start
```

## Project Structure

```
scrollTech/
├── backend/
│   ├── app/
│   │   ├── models/
│   │   ├── services/
│   │   ├── api/
│   │   └── utils/
│   ├── config/
│   ├── requirements.txt
│   └── main.py
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   └── utils/
│   ├── public/
│   └── package.json
├── config/
│   ├── tech_sites.json
│   └── ai_niches.csv
└── README.md
