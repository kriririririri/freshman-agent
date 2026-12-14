from journal import read_events


def build_report(path=None):
    events = read_events(path) if path else read_events()
    by_category = {}
    handoffs = 0

    for event in events:
        if event["activity"] == "classified":
            category = event["category"]
            by_category[category] = by_category.get(category, 0) + 1
        if event["activity"] == "handed_to_staff":
            handoffs += 1

    if not by_category:
        return "Обращений пока нет."

    lines = ["Обращения по категориям:"]
    for category, count in sorted(by_category.items()):
        lines.append(f"  {category}: {count}")
    lines.append(f"Передано сотруднику: {handoffs}")
    return "\n".join(lines)
