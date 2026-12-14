
from collections import defaultdict


def group_parent_documents(chunks):
    groups = defaultdict(list)

    for chunk in chunks:
        groups[chunk["file_name"]].append(chunk)

    parents = []

    for filename, children in groups.items():
        parent = dict(children[0])

        parent["text"] = "\n\n".join(
            child["text"] for child in children
        )

        parent["file_name"] = filename
        parent["child_count"] = len(children)

        parents.append(parent)

    return parents
