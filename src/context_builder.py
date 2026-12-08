
def build_context(results):

    context = ""

    for number, result in enumerate(results, start=1):

        context += f"""
        SOURCE {number}

        {result}

        --------------------
        """

    return context
