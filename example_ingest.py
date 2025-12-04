from antigravity_rag import ingest_and_index
import os

# Create a dummy file for testing
with open("sample.txt", "w") as f:
    f.write("Our company offers massage services for $100. We are open 9am-5pm.")

print("Ingesting sample.txt...")
result = ingest_and_index(["sample.txt"])
print(result)

os.remove("sample.txt")
