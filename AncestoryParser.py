from bs4 import BeautifulSoup
import os
import re
import argparse

class Person:
    birthPlace: str
    deathPlace: str

    def __init__(self, person_id):
        self.id = int(person_id)
        self.name = None
        self.relations = []
        self.birthDate = ''
        self.birthPlace = ''
        self.deathDate = ''
        self.deathPlace = ''


class Relation:
    def __init__(self, person_id):
        #ID of other Person
        self.id = person_id
        #Type of Relation (e.g. brother, mother, etc)
        self.relation = None


def process_args():
    parser = argparse.ArgumentParser(description='Process a download of an geneology.com user website.')
    parser.add_argument('--web-root', '-r', type=str, action='append', dest='web_roots',
                        help="The directory where all your user pages were downloaded to")
    return parser.parse_args()



def process_file(file_contents, file_id):
    soup = BeautifulSoup(file_contents, 'html.parser')

    # Name
    person_name = soup.body.main.div.b.get_text().strip()

    # Init object
    p = Person(file_id)
    p.name = person_name

    # Birth date and place
    text_content = soup.body.main.div.get_text()

    # Try verbose format first: "born DATE in PLACE and died DATE in PLACE"
    verbose_pattern = re.search(r'born\s+([^,]+?)\s+in\s+([^,]+?)\s+and\s+died\s+([^,]+?)\s+in\s+(.+?)\.', text_content)
    if verbose_pattern:
        p.birthDate = verbose_pattern.group(1).strip()
        p.birthPlace = verbose_pattern.group(2).strip()
        p.deathDate = verbose_pattern.group(3).strip()
        p.deathPlace = verbose_pattern.group(4).strip()
    else:
        # Try abbreviated format: "b. DATE" and "d. DATE"
        # Match birth: b. DATE, PLACE or just b. DATE
        birth_pattern = re.search(r'b\.\s+([^,]+?)(?:,\s+([^,]+?))?(?=,\s+d\.|\.)', text_content)
        if birth_pattern:
            p.birthDate = birth_pattern.group(1).strip()
            if birth_pattern.group(2):
                p.birthPlace = birth_pattern.group(2).strip()

        # Match death: d. DATE, PLACE or just d. DATE
        death_pattern = re.search(r'd\.\s+([^,]+?)(?:,\s+(.+?))?\.', text_content)
        if death_pattern:
            p.deathDate = death_pattern.group(1).strip()
            if death_pattern.group(2):
                p.deathPlace = death_pattern.group(2).strip()

    return p

#todo: make function to check all relations and make sure they exist


def transform_name(name):
    '''Transform a name into the proper format for writing to GEDCOM'''
    # GEDCOM format is: Given Names /Surname/
    # Assume the last word is the surname
    parts = name.strip().split()
    if len(parts) == 0:
        return ''
    elif len(parts) == 1:
        # Only one name part, treat as surname
        return '/' + parts[0] + '/'
    else:
        # Last part is surname, rest are given names
        given_names = ' '.join(parts[:-1])
        surname = parts[-1]
        return given_names + ' /' + surname + '/'


def generate_GEDCOM(person_list):
    output_file = open('output.ged', 'w')
    output_string = '''0 HEAD
1 SOUR PAF
2 NAME Ancestry Online
2 VERS 5.5.1
1 DATE 25 DEC 2018
1 GEDC
2 VERS 5.5.1
2 FORM LINEAGE-LINKED
1 CHAR ANSEL
1 SUBM @U1@
'''
    for _person in person_list:
        print(_person.name, _person.id, _person.birthDate, _person.birthPlace,_person.deathDate, _person.deathPlace)
        output_string += "0 @I" + str(_person.id) + "@ INDI\n"
        output_string += "1 NAME " + str(transform_name(_person.name)) + '\n'
    output_string += '''0 @U1@ SUBM
1 NAME Submitter
0 TRLR'''

    output_file.write(output_string)
    output_file.close()

if __name__ == '__main__':
    personList = []

    args = process_args()
    for web_dir in args.web_roots:
        for f in os.listdir(web_dir):
            personID = f.split('-')[1].split('.')[0]
            if personID.isnumeric():
                retObj = process_file(open(web_dir + '/' + f).read(), personID)
                if retObj is not None:
                    personList.append(retObj)

    generate_GEDCOM(personList)
    #for Person in person_list:
    #    print(Person.name,Person.person_id)

