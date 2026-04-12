import pandas as pd
from sklearn.tree import DecisionTreeClassifier
from sklearn.preprocessing import LabelEncoder


class RouteModePredictor:
    def __init__(self, csv_path="route_mode_dataset.csv"):
        self.csv_path = csv_path
        self.model = DecisionTreeClassifier(max_depth=4, random_state=42)

        self.weather_encoder = LabelEncoder()
        self.urgency_encoder = LabelEncoder()
        self.accessibility_encoder = LabelEncoder()
        self.indoor_encoder = LabelEncoder()
        self.shortcuts_encoder = LabelEncoder()
        self.target_encoder = LabelEncoder()

        self._train()

    def _train(self):
        df = pd.read_csv(self.csv_path)

        X = pd.DataFrame({
            "weather": self.weather_encoder.fit_transform(df["weather"]),
            "urgency": self.urgency_encoder.fit_transform(df["urgency"]),
            "accessibility_needed": self.accessibility_encoder.fit_transform(df["accessibility_needed"]),
            "prefers_indoor": self.indoor_encoder.fit_transform(df["prefers_indoor"]),
            "avoid_shortcuts": self.shortcuts_encoder.fit_transform(df["avoid_shortcuts"]),
        })

        y = self.target_encoder.fit_transform(df["best_mode"])
        self.model.fit(X, y)

    def predict_mode(self, weather, urgency, accessibility_needed, prefers_indoor, avoid_shortcuts):
        row = pd.DataFrame([{
            "weather": self.weather_encoder.transform([weather])[0],
            "urgency": self.urgency_encoder.transform([urgency])[0],
            "accessibility_needed": self.accessibility_encoder.transform([accessibility_needed])[0],
            "prefers_indoor": self.indoor_encoder.transform([prefers_indoor])[0],
            "avoid_shortcuts": self.shortcuts_encoder.transform([avoid_shortcuts])[0],
        }])

        pred = self.model.predict(row)[0]
        return self.target_encoder.inverse_transform([pred])[0]