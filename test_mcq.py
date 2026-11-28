# from services.mcq_generator import MCQGenerator
# import json

# generator = MCQGenerator()

# chunks = [
#     {
#         "chunk_id": "file_1_chunk_0",
#         "text": (
#             "Supervised learning uses labeled data to "
#             "learn a mapping from inputs to outputs."
#         ),
#     },
#     {
#         "chunk_id": "file_1_chunk_1",
#         "text": (
#             "Classification predicts discrete categories, "
#             "while regression predicts continuous values."
#         ),
#     },
# ]

# questions = generator.generate_mcqs(
#     chunks=chunks,
#     question_count=2,
#     topic_name="Machine Learning",
# )

# print(json.dumps(questions, indent=2))
# from services.mcq_generator import MCQGenerator

# generator = MCQGenerator()

# chunks = [
#     {
#         "chunk_id": "file_12_chunk_3",
#         "text": """
#         Supervised learning is a machine learning approach
#         where a model learns from labeled training data.
#         Decision trees and logistic regression are examples
#         of supervised learning algorithms.
#         """
#     }
# ]

# result = generator.generate_mcqs(
#     chunks=chunks,
#     question_count=2,
#     topic_name="Supervised Learning",
# )

# for index, question in enumerate(result, start=1):
#     print(f"\nQuestion {index}:")
#     print(question)
# from services.subjective_generator import SubjectiveGenerator

# generator = SubjectiveGenerator(
#     model_name="qwen3:1.7b"
# )

# chunks = [
#     {
#         "chunk_id": "file_12_chunk_3",
#         "text": """
#         Supervised learning is a machine learning approach
#         where a model learns from labeled training data.
#         Decision trees and logistic regression are examples
#         of supervised learning algorithms.
#         """
#     }
# ]

# result = generator.generate_questions(
#     chunks=chunks,
#     question_count=2,
#     topic_name="Supervised Learning",
# )

# for index, question in enumerate(result, start=1):
#     print(f"\nQuestion {index}:")
#     print(question)

# import os
# from ollama import Client
# from dotenv import load_dotenv
# load_dotenv()

# client = Client(
#     host="https://ollama.com",
#     headers={"Authorization": "Bearer " + os.environ["OLLAMA_API_KEY"]},
# )
# resp = client.chat(
#     model="glm-5.3-flash:cloud",
#     messages=[{"role": "user", "content": "Say hello"}],
# )
# print(resp["message"]["content"])
# for m in client.list()["models"]:
#     print(m["model"])

import os
from groq import Groq
from dotenv import load_dotenv
load_dotenv()

api_key = os.environ["GROQ_API_KEY"]
if not api_key:
    raise RuntimeError("Set the GROQ_API_KEY environment variable first.")

client = Groq(api_key=api_key)

try:
    response = client.chat.completions.create(
        model="qwen/qwen3.8-27b",  # Replace with the exact ID from Playground
        messages=[
            {
                "role": "user",
                "content": (
                    "Create one multiple-choice question about photosynthesis. "
                    "Return the question, four options, the correct answer, "
                    "and a short explanation."
                ),
            }
        ],
        temperature=0.2,
        max_completion_tokens=300,
    )

    print(response.choices[0].message.content)
    if response.usage:
        print(f"\nToken usage: {response.usage}")

except Exception as exc:
    print(f"Groq request failed: {exc}")