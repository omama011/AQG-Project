from typing import List
import numpy as np
from schemas import Chunk,Topic,TopicDiscoveryResult
import math
from sklearn.cluster import KMeans
from collections import defaultdict
from sklearn.feature_extraction.text import TfidfVectorizer

class TopicDiscoveryService:
    """
    Responsible for:
    1. Discovering topics from document chunks.
    2. Generating labels for discovered topics.
    3. Building Topic objects.
    """

    def discover(
        self,
        chunks: List[Chunk]
    ) -> TopicDiscoveryResult:
        """
        Main entry point.

        Returns:
            TopicDiscoveryResult
        """

        # Step 1: Determine number of clusters
        k = self.determine_k(len(chunks))
        embeddings = np.array([
                chunk.embedding
                for chunk in chunks
            ])

        # Step 2: Cluster embeddings
        cluster_labels = self._cluster_embeddings(
            embeddings,
            k
        )

        # Step 3: Group chunks by cluster
        grouped_chunks = self._group_chunks(
            chunks,
            cluster_labels
        )

        # Step 4: Generate topic labels
        topics = self._label_topics(
            grouped_chunks
        )

        # Step 5: Build mapping
        return self._build_result(topics)

    # ----------------------------------------------------
    # Clustering
    # ----------------------------------------------------

    # def determine_k(self,num_chunks: int) -> int:
    #    return max(2, min(10, round(math.sqrt(num_chunks))))

    def determine_k(self, num_chunks: int) -> int:
        if num_chunks <= 1:
            return 1

        k = max(2, min(8, num_chunks // 8))

        return min(k, num_chunks)

    def _cluster_embeddings(
        self,
        embeddings: np.ndarray,
        k: int
    ) -> np.ndarray:
        """
        Runs KMeans.

        Returns:
            Cluster label for every chunk.
        """
        kmeans=KMeans(n_clusters=k,random_state=42,n_init=10)
        labels=kmeans.fit_predict(embeddings)
        return labels

    # ----------------------------------------------------
    # Grouping
    # ----------------------------------------------------

    def _group_chunks(
        self,
        chunks: List[Chunk],
        labels: np.ndarray
    ) -> dict:
        """
        Groups chunks according to cluster label.

        Returns:

        {
            0: [Chunk, Chunk],
            1: [Chunk, Chunk, Chunk]
        }
        """
        grouped_chunks = defaultdict(list)
        for chunk, label in zip(chunks, labels):
            grouped_chunks[label].append(chunk)

        return dict(grouped_chunks)

    # ----------------------------------------------------
    # Topic Labeling
    # ----------------------------------------------------

    def _label_topics(
        self,
        grouped_chunks: dict
    ) -> List[Topic]:
        """
        Generates Topic objects.

        For every cluster:
            - Generate TF-IDF keywords
            - Create topic name
            - Create Topic object
        """
        topics = []
        chunk_topic_map = {}
        #Iterate over clusters and extract chunk texts
        for (cluster_id,chunks) in grouped_chunks.items():
            texts = [ chunk.text for chunk in chunks ]


            #Generate keywords for topics (use TF-IDF)
            keywords=self._generate_keywords(texts)
            topic_name=self._generate_topic_name(keywords)
            topic_id = f"topic_{cluster_id}"
            for chunk in chunks:
               chunk.topic_id = topic_id
            chunk_ids = [
                    chunk.id
                    for chunk in chunks
                ]
            #Generate topic name
            topic=Topic(
              id=topic_id,
              name=topic_name,
              keywords=keywords,
              chunk_ids=chunk_ids,
              chunk_count=len(chunk_ids)
            )
            topics.append(topic)
        return topics
        


    def _generate_keywords(
        self,
        texts: list,
        top_n:int=10
    ) -> list[str]:
        """
        Uses TF-IDF.

        Returns top keywords.
        """
        vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2),      # unigrams + bigrams
        max_features=100
        )

        tfidf_matrix = vectorizer.fit_transform(texts)

        feature_names = vectorizer.get_feature_names_out()

        scores = np.asarray(
            tfidf_matrix.sum(axis=0)
        ).flatten()

        top_indices = scores.argsort()[::-1][:top_n]

        keywords = [
            feature_names[i]
            for i in top_indices
        ]
        return keywords
        

    def _generate_topic_name(
        self,
        keywords: list[str]
    ) -> str:
        """
        Converts keywords into a readable topic name.

        Example

        ["cpu scheduling",
         "round robin",
         "fcfs"]

        ->

        CPU Scheduling
        """
        if not keywords:
           return "Unknown Topic"

        return keywords[0].title()

    # ----------------------------------------------------
    # Result Builder
    # ----------------------------------------------------

    def _build_result(
        self,
        topics: List[Topic]
    ) -> TopicDiscoveryResult:
        """
        Builds

        TopicDiscoveryResult

        containing

        topics

        +

        chunk_topic_map
        """
        return TopicDiscoveryResult(topics=topics)