class Person:
    def __init__(self, id=None, first_name=None, middle_name=None, last_name=None, maiden_name=None,
                 birthday=None, sex=None, birth_location=None, death_date=None, death_location=None,
                 country_of_origin=None, education_degree=None, misc_info=None):
        self.id = id
        self.first_name = first_name
        self.middle_name = middle_name
        self.last_name = last_name
        self.maiden_name = maiden_name
        self.birthday = birthday
        self.sex = sex
        self.birth_location = birth_location
        self.death_date = death_date
        self.death_location = death_location
        self.country_of_origin = country_of_origin
        self.education_degree = education_degree
        self.misc_info = misc_info
    def to_tuple(self):
        return (
            self.first_name,
            self.middle_name,
            self.last_name,
            self.maiden_name,
            self.birthday,
            self.sex,
            self.birth_location,
            self.death_date,
            self.death_location,
            self.country_of_origin,
            self.education_degree,
            self.misc_info
        )