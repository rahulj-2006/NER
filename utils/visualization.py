def get_chart_data(counts):
    """
    Format entity counts for frontend charts.
    """
    return {
        "labels": list(counts.keys()),
        "data": list(counts.values())
    }
