import json
import re
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class SmartFAQChatbot:

    def __init__(self, data_file="faq_data.json"):
        self.data_file = Path(__file__).parent / data_file
        self.faqs = []
        self.vectorizer = TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2),
            stop_words="english"
        )
        self.question_vectors = None

        self.load_faqs()

    def load_faqs(self):
        with open(self.data_file, "r", encoding="utf-8") as file:
            data = json.load(file)

        self.faqs = []

        for category, questions in data["categories"].items():
            for item in questions:
                self.faqs.append({
                    "category": category,
                    "question": item["question"],
                    "answer": item["answer"]
                })

        self.question_vectors = self.vectorizer.fit_transform(
            [faq["question"] for faq in self.faqs]
        )

    def get_response(self, user_question):

        user_question = user_question.strip()

        if not user_question:
            return {
                "answer": "Please enter a question.",
                "score": 0,
                "category": "Unknown",
                "matched_question": None
            }

        clean_question = re.sub(
            r"[^\w\s]", "", user_question.lower()
        )

        user_vector = self.vectorizer.transform([clean_question])

        similarities = cosine_similarity(
            user_vector,
            self.question_vectors
        )[0]

        best_match = similarities.argmax()
        score = float(similarities[best_match])

        matched_faq = self.faqs[best_match]

        if score >= 0.25:
            return {
                "answer": matched_faq["answer"],
                "score": round(score * 100, 2),
                "category": matched_faq["category"],
                "matched_question": matched_faq["question"]
            }

        return {
            "answer": "Sorry, I couldn't find a suitable answer. Please try asking differently.",
            "score": round(score * 100, 2),
            "category": "Unknown",
            "matched_question": None
        }

    def get_categories(self):
        return sorted(set(
            faq["category"] for faq in self.faqs
        ))

    def get_sample_questions(self, category=None):

        if category is None:
            return [faq["question"] for faq in self.faqs[:5]]

        return [
            faq["question"]
            for faq in self.faqs
            if faq["category"] == category
        ]