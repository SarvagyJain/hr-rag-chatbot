from src.vectorstore import get_vectorstore


def show(title, results):
    print(f"\n=== {title} ===")
    for doc, score in results:
        m = doc.metadata
        preview = doc.page_content[:110].replace("\n", " ")
        print(f"[{score:.3f}] {m['filename']} p.{m['page']} "
              f"(state={m['state']}, scope={m['scope']}, cat={m['category']})")
        print(f"        {preview}...")


def main():
    vs = get_vectorstore()
    print("Total chunks:", vs._collection.count())

    q = "How many casual leave days do employees get?"

    show("1. No filter",
         vs.similarity_search_with_score(q, k=4))

    show("2. Karnataka addendum only",
         vs.similarity_search_with_score(q, k=3, filter={"state": "Karnataka"}))

    show("3. Common leave policy only",
         vs.similarity_search_with_score(
             q, k=3,
             filter={"$and": [{"scope": "common"}, {"category": "leave"}]}))

    show("4. Different topic: expense claims",
         vs.similarity_search_with_score("What is the limit for expense claims?", k=3))


if __name__ == "__main__":
    main()