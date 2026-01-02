class Relation:
    def __init__(self, person1_id=None, person2_id=None, relation=None):
        self.person1_id = person1_id
        self.person2_id = person2_id
        self.relation = relation
    def to_tuple(self):
        return (
            self.person1_id,
            self.person2_id,
            self.relation
        )