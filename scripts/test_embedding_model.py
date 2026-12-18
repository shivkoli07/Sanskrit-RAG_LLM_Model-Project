
from sentence_transformers import SentenceTransformer

MODEL_NAME = "Bheri/ithasa-labse-en-sa"

print("=" * 55)
print(" SANSKRIT RAG EMBEDDING MODEL TEST")
print("=" * 55)

print("\nLoading embedding model...")

model = SentenceTransformer(MODEL_NAME)

print("Model loaded successfully!")

# Test sentences in all three project languages
sentences = [
    "धर्मक्षेत्रे कुरुक्षेत्रे समवेता युयुत्सवः।",
    "What did the sons of Dhritarashtra and Pandu do?",
    "धृतराष्ट्र और पाण्डु के पुत्रों ने क्या किया?"
]

print("\nGenerating sample embeddings...")

embeddings = model.encode(
    sentences,
    normalize_embeddings=True,
    convert_to_numpy=True
)

print("\nEmbedding results:")
print("Number of sentences:", len(sentences))
print("Embedding shape:", embeddings.shape)

print("\nChecking numerical values:")

for index, embedding in enumerate(embeddings):
    print(
        f"Sentence {index + 1}: "
        f"{len(embedding)} dimensions"
    )

print("\nEmbedding model test completed!")
