import pandas as pd
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import classification_report, accuracy_score


def main():
    df = pd.read_csv("route_mode_dataset.csv")

    weather_encoder = LabelEncoder()
    urgency_encoder = LabelEncoder()
    accessibility_encoder = LabelEncoder()
    indoor_encoder = LabelEncoder()
    shortcuts_encoder = LabelEncoder()
    target_encoder = LabelEncoder()

    X = pd.DataFrame({
        "weather": weather_encoder.fit_transform(df["weather"]),
        "urgency": urgency_encoder.fit_transform(df["urgency"]),
        "accessibility_needed": accessibility_encoder.fit_transform(df["accessibility_needed"]),
        "prefers_indoor": indoor_encoder.fit_transform(df["prefers_indoor"]),
        "avoid_shortcuts": shortcuts_encoder.fit_transform(df["avoid_shortcuts"]),
    })

    y = target_encoder.fit_transform(df["best_mode"])

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.25,
        random_state=42,
        stratify=y
    )

    model = DecisionTreeClassifier(max_depth=4, random_state=42)
    model.fit(X_train, y_train)

    preds = model.predict(X_test)

    print("Accuracy:", accuracy_score(y_test, preds))
    print("\nClassification Report:\n")
    print(classification_report(
        y_test,
        preds,
        labels=list(range(len(target_encoder.classes_))),
        target_names=target_encoder.classes_,
        zero_division=0
    ))


if __name__ == "__main__":
    main()