from lead_scorer.models import LeadTier


def normalize(value):
    return '_'.join(value.strip().lower().split())


class QualificationEngine:
    def __init__(self, config):
        self.min_score = config['min_score']
        self.weights = config['weights']
        self.scoring = config['scoring']

    def assess(self, lead):
        breakdown = {}
        for field, weight in self.weights.items():
            value = getattr(lead, field, None)
            key = normalize(value) if value else ''
            table = self.scoring[field]
            known = key in table
            status = 'matched' if known else ('missing' if not key else 'unmapped')
            points = table[key] * weight / 100 if known else 0
            breakdown[field] = {'status': status, 'points': round(points, 4), 'weight': weight}
        score = round(sum(v['points'] for v in breakdown.values()))
        coverage = sum(v['weight'] for v in breakdown.values() if v['status'] == 'matched')
        return score, coverage, breakdown

    def classify_tier(self, score):
        if score >= 85: return LeadTier.HOT
        if score >= self.min_score: return LeadTier.WARM
        if score >= 40: return LeadTier.COLD
        if score >= 20: return LeadTier.NURTURE
        return LeadTier.DISQUALIFIED
