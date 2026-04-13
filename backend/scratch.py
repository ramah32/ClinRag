from fastembed import SparseTextEmbedding
model = SparseTextEmbedding("Qdrant/bm25")
out = list(model.embed(["hello world"]))
print("Indices:", out[0].indices)
print("Values:", out[0].values)
