# Subscription Churn Prediction System

A machine learning and database integration project that predicts the likelihood of customer subscription cancellation using PostgreSQL and Python.

## Project Overview

The aim of this project is to analyze customer subscription data, predict potential cancellations, and store machine learning results directly in a PostgreSQL database.

The system uses the Telco Customer Churn dataset from Kaggle, containing 7,043 customer records.

## Technologies

- **Python:** Data processing and machine learning
- **PostgreSQL 16:** Relational database management
- **Scikit-learn:** Machine learning algorithms
- **Pandas:** Data manipulation and preprocessing
- **Streamlit:** Interactive dashboard
- **Plotly:** Data visualization
- **Docker:** Database deployment

## Machine Learning Models

Two classification algorithms were implemented and evaluated:

- Logistic Regression
- Random Forest

The dataset was divided into 80% training data and 20% test data.

### Model Performance

| Metric | Logistic Regression | Random Forest |
|---|---:|---:|
| Accuracy | 0.806 | 0.786 |
| Precision | 0.656 | 0.621 |
| Recall | 0.567 | 0.503 |
| F1-score | 0.608 | 0.555 |

Logistic Regression achieved better results across all four evaluation metrics.

## Database Architecture

The project uses PostgreSQL to maintain a two-way data flow between the database and machine learning models.

Main database tables:

- `subscribers`: Customer subscription records.
- `predictions`: Customer cancellation predictions.
- `model_metrics`: Model evaluation results.
- `feature_importance`: Feature importance information.

Predictions and model evaluation results are written back to PostgreSQL.

## System Architecture

The application consists of the following components:

1. PostgreSQL database running in Docker.
2. Python-based data processing and model training.
3. Scikit-learn classification models.
4. Streamlit dashboard for displaying predictions and analytics.

## Installation and Usage

### 1. Clone the repository

```bash
git clone https://github.com/melekagaoglu/abonelik-iptal-riski.git
cd abonelik-iptal-riski
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Add the dataset

Download the Telco Customer Churn dataset from Kaggle.

Place the CSV file inside the `data/` folder and rename it to `veri.csv`.

### 4. Start PostgreSQL

```bash
docker compose up -d
```

### 5. Load the dataset into PostgreSQL

```bash
python src/yukle.py
```

### 6. Train the machine learning models

```bash
python src/egit.py
```

### 7. Run the dashboard

```bash
streamlit run src/app.py
```

## Limitations and Future Improvements

- Improve recall to identify more customers likely to cancel.
- Experiment with class balancing techniques.
- Evaluate additional machine learning algorithms.
- Implement periodic model retraining.

## Author

**Melek Ağaoğlu**

Computer Engineering Student

GitHub: [@melekagaoglu](https://github.com/melekagaoglu)

---

This project was developed as part of a database and machine learning integration project.
