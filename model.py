import pandas as pd
from sklearn.model_selection import train_test_split
from xgboost import XGBRegressor
import pickle

data = pd.read_csv("student_data.csv")

X = data[['AAT','GAT','Math','English','CS']]
y = data['Final_GPA']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)

model = XGBRegressor()
model.fit(X_train, y_train)

pickle.dump(model, open("model.pkl", "wb"))

print("Model trained successfully!")