import json
from pathlib import Path

import numpy as np
from datasets import Dataset
from sklearn.metrics import accuracy_score, f1_score
from transformers import (
    AutoModelForSequenceClassification,
    AutoTokenizer,
    Trainer,
    TrainingArguments,
)

project_dir = Path(__file__).resolve().parent.parent
data_dir = project_dir / "data" / "islenmis_veri"
model_dir = project_dir / "models" / "berturk"
results_dir = project_dir / "results"
model_name = "dbmdz/bert-base-turkish-cased"
label_names = {0: "weak", 1: "average", 2: "excellent"}


def load_data(filename, limit):
    records = []
    with open(data_dir / filename, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                records.append(json.loads(line))
                if len(records) >= limit:
                    break
    if not records:
        raise ValueError(f"Veri bulunamadı: {data_dir / filename}")
    return records


def prepare_dataset(filename, limit, tokenizer):
    dataset = Dataset.from_list(load_data(filename, limit))

    def tokenize_batch(batch):
        encoded = tokenizer(
            ["Soru: " + question + " [SEP] Cevap: " + answer for question, answer in zip(batch["question"], batch["answer_text"])],
            truncation=True,
            padding="max_length",
            max_length=128,
        )
        encoded["labels"] = batch["label"]
        return encoded

    return dataset.map(tokenize_batch, batched=True, remove_columns=dataset.column_names)


def compute_metrics(prediction):
    predicted = np.argmax(prediction.predictions, axis=-1)
    labels = prediction.label_ids
    return {
        "accuracy": accuracy_score(labels, predicted),
        "f1_macro": f1_score(labels, predicted, average="macro"),
        "f1_weak": f1_score(labels, predicted, labels=[0], average="macro", zero_division=0),
        "f1_average": f1_score(labels, predicted, labels=[1], average="macro", zero_division=0),
        "f1_excellent": f1_score(labels, predicted, labels=[2], average="macro", zero_division=0),
    }


if __name__ == "__main__":
    print("Tokenizer yükleniyor...")
    tokenizer = AutoTokenizer.from_pretrained(model_name)

    print("İlk 600 eğitim ve 150 doğrulama örneği hazırlanıyor...")
    train_dataset = prepare_dataset("train.jsonl", 600, tokenizer)
    eval_dataset = prepare_dataset("val.jsonl", 150, tokenizer)

    print("BERTurk sınıflandırma modeli yükleniyor...")
    model = AutoModelForSequenceClassification.from_pretrained(
        model_name,
        num_labels=3,
        id2label=label_names,
        label2id={name: index for index, name in label_names.items()},
    )

    training_args = TrainingArguments(
        output_dir=str(model_dir / "checkpoint"),
        num_train_epochs=1,
        per_device_train_batch_size=2,
        per_device_eval_batch_size=2,
        eval_strategy="epoch",
        save_strategy="no",
        logging_steps=25,
        report_to="none",
        use_cpu=True,
        dataloader_num_workers=0,
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=eval_dataset,
        compute_metrics=compute_metrics,
        tokenizer=tokenizer,
    )

    print("Küçük CPU deneme eğitimi başlıyor...")
    trainer.train()
    metrics = trainer.evaluate()
    trainer.save_model(str(model_dir))
    tokenizer.save_pretrained(str(model_dir))
    results_dir.mkdir(parents=True, exist_ok=True)
    with open(results_dir / "berturk_deneme_metrics.json", "w", encoding="utf-8") as file:
        json.dump(metrics, file, ensure_ascii=False, indent=2)
    print("Deneme tamamlandı. Metrikler:", metrics)
    print("Model kaydedildi:", model_dir)
