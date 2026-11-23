
class QuestionPlanner:

    def plan(self, topics: list, question_count: int) -> list[dict]:
        """
        Allocate the requested number of questions across topics
        proportionally to each topic's chunk_count.

        Returns a list of dictionaries containing topic details
        and the allocated question count.
        """

        if question_count <= 0:
            raise ValueError("question_count must be greater than zero")

        if not topics:
            raise ValueError("At least one topic is required")

        # Ignore topics that have no chunks available
        usable_topics = [
            topic for topic in topics
            if topic.chunk_count > 0
        ]

        if not usable_topics:
            raise ValueError("No topics have usable chunks")

        total_chunks = sum(
            topic.chunk_count for topic in usable_topics
        )

        # Calculate each topic's ideal and initial allocation
        allocations = []

        for topic in usable_topics:
            ideal = (
                topic.chunk_count / total_chunks
            ) * question_count

            base_count = int(ideal)

            allocations.append({
                "topic_id": topic.topic_id,
                "document_id": topic.document_id,
                "topic_name": topic.name,
                "chunk_count": topic.chunk_count,
                "question_count": base_count,
                "remainder": ideal - base_count,
            })

        # Distribute remaining questions by largest remainder
        remaining = question_count - sum(
            item["question_count"] for item in allocations
        )

        ranked = sorted(
            range(len(allocations)),
            key=lambda i: allocations[i]["remainder"],
            reverse=True,
        )

        for i in ranked[:remaining]:
            allocations[i]["question_count"] += 1

        # Remove internal calculation field
        for item in allocations:
            del item["remainder"]

        return allocations
