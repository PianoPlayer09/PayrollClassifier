#%% IMPORTS
import pandas as pd
from sklearn.model_selection import KFold
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import ComplementNB
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.metrics import classification_report, accuracy_score
from preprocessing import preprocess
from sklearn.utils.class_weight import compute_class_weight
import numpy as np


#%% LOAD DATA
data = pd.read_csv('data.csv')


#%% PREPROCESS TEXT
data["clean_text"] = data["email_text"].apply(preprocess)
X = data["clean_text"]
y = data["label"]


#%% DEFINE CLASS WEIGHTS (WE APPLY THEM VIA sample_weight, NOT class_weight)
class_weights = {
    "Pay Run Request": 0.5,
    "Employee Changes": 1.0,
    "Employee Termination": 1.5,
    "General Questions": 1.0,
    "Late Hours Submission": 1.2,
    "Missed Payroll / Missing Employee": 1.3,
    "New Hire Setup": 1.0
}


#%% BUILD MODEL (NO class_weight HERE)
clf = ComplementNB()

model = Pipeline([
    ("tfidf", TfidfVectorizer(ngram_range=(1,2))),
    ("clf", clf)
])


#%% 5-FOLD CROSS VALIDATION
kf = KFold(n_splits=5, shuffle=True, random_state=42)

all_predictions = []
all_true = []

for train_index, test_index in kf.split(X):
    X_train, X_test = X.iloc[train_index], X.iloc[test_index]
    y_train, y_test = y.iloc[train_index], y.iloc[test_index]

    # Create per-sample weights
    sample_weight = [class_weights[label] for label in y_train]


    # Fit classifier with weights
    model.fit(X_train, y_train, clf__sample_weight=sample_weight)

    # Predict
    y_pred = model.predict(X_test)

    all_predictions.extend(y_pred)
    all_true.extend(y_test)


#%% EVALUATION (All folds combined)
print("\n=== FINAL MODEL PERFORMANCE ===")
print("Accuracy:", accuracy_score(all_true, all_predictions))
print(classification_report(all_true, all_predictions))


#%% SHOW MISCLASSIFICATIONS FROM LAST FOLD
results = pd.DataFrame({
    "email_text": X_test,
    "true_label": y_test,
    "predicted_label": y_pred
})

mistakes = results[results["true_label"] != results["predicted_label"]]

print("\n=== MISCLASSIFIED EMAILS (LAST FOLD) ===")
print(mistakes)
#%% SAVE MODEL
# import joblib
# joblib.dump(model, "bayes_model.joblib")