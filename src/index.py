import math
from collections import Counter, defaultdict

from src.tokenize import tokenize_path


class Postings:
    def __init__(self):
        self.paths = []  # doc_id -> path
        self._postings_tf = defaultdict(list)  # term -> list[(doc_id, tf)]
        self._df = Counter()  # term -> document frequency
        self.postings = {}  # term -> list[(doc_id, w_td)]
        self.idf = {}  # term -> idf
        self.document_euclidean_norms = []  # doc_id -> ||d||
        self.doc_lengths = {}  # doc_id -> number of tokens
        self.avg_doc_length = 0.0

    def add_document(self, path: str):
        doc_id = len(self.paths)  # could also be a UUID
        self.paths.append(path)
        tokens = tokenize_path(path)
        self.doc_lengths[doc_id] = len(tokens)

        tf = Counter(tokens)

        # Update df once per term per doc
        for term in tf.keys():
            self._df[term] += 1

        # Save "local" tf in postings
        for term, count in tf.items():
            self._postings_tf[term].append(
                (doc_id, count)
            )  # (doc id ordered by default)

    def normalized_tf(self, tf, doc_length):
        """
        Normalizing for document length -> weight tf\n
        """
        if self.avg_doc_length == 0:
            self.avg_doc_length = sum(self.doc_lengths) / len(self.doc_lengths)
        K = 2  # how quickly frequency saturates
        return tf / (tf + K * (doc_length) / self.avg_doc_length)

    def idf_weight(self, n_documents: int, df: int) -> float:
        return math.log((n_documents + 1) / (df + 1)) + 1.0

    def gram_rebalance(self, term: str) -> float:
        # grams are disadvantaged to balance out their frequency
        if term.startswith("gram:"):
            return 0.2
        return 1.0

    def finalize(self):

        # Rare words important -> weight idf
        n_documents = len(self.paths)

        # Compute idf for all terms
        self.idf = {t: self.idf_weight(n_documents, df) for t, df in self._df.items()}

        # Convert postings to tf-idf weights, accumulate doc norms
        weighted_squares = [0.0] * n_documents
        self.postings = {}
        for term, postings_list in self._postings_tf.items():
            idf = self.idf[term]
            weighted_postings_list = []
            for doc_id, tf in postings_list:
                weight = (
                    self.normalized_tf(tf, self.doc_lengths[doc_id])
                    * idf
                    * self.gram_rebalance(term)
                )
                weighted_postings_list.append((doc_id, weight))
                weighted_squares[doc_id] += weight * weight
            self.postings[term] = weighted_postings_list

        # convert to euclidian
        self.document_euclidean_norms = [
            math.sqrt(weighted_square) if weighted_square > 0 else 1.0
            for weighted_square in weighted_squares
        ]

    def search(self, query: str):
        tokens = tokenize_path(query)
        query_tfs = Counter(tokens)

        # Weight query terms
        weights = {}
        sum_of_squared_weights = 0.0
        for term, tf in query_tfs.items():
            if term not in self.idf:
                continue
            query_weight = (
                self.normalized_tf(tf, len(tokens))
                * self.idf[term]
                * self.gram_rebalance(term)
            )
            weights[term] = query_weight
            sum_of_squared_weights += query_weight * query_weight
        query_euclidean_norm = (
            math.sqrt(sum_of_squared_weights) if sum_of_squared_weights > 0 else 1.0
        )

        # Dot products: accumulate weights over postings of query terms
        dot_products = {doc_id: 0.0 for doc_id in range(len(self.paths))}
        for query_term, query_weight in weights.items():
            for doc_id, document_weight in self.postings.get(query_term, ()):
                dot_products[doc_id] += query_weight * document_weight

        # Cosine similarity
        results = []
        for doc_id, dot_product in dot_products.items():
            cosine_similarity = dot_product / (
                self.document_euclidean_norms[doc_id] * query_euclidean_norm
            )
            results.append((cosine_similarity, self.paths[doc_id]))
        results.sort(reverse=True)
        # return [(score, self.paths[doc_id]) for score, doc_id in results[:k]]
        return results


def build_index(stdin) -> Postings:
    idx = Postings()
    for line in stdin:
        path = line.strip()
        if path:
            idx.add_document(path)
    idx.finalize()
    return idx
