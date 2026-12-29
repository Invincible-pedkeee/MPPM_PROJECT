from pathlib import Path
from xml.etree import ElementTree as ET

import pytest
from rdflib import RDFS
from app import create_app
from application import store
from application.cim_profile.cim_profile import CIMProfile, CIMS, local_name

PROFILE = Path(__file__).resolve().parents[1] / 'profiles' / 'FTN_49_PR52_2023.xml'
CONCRETE = {'Terminal', 'PowerTransformer', 'PowerTransformerEnd', 'PSRType', 'RatioTapChanger'}


@pytest.fixture
def profile():
    return CIMProfile(str(PROFILE))


def test_hierarchy(profile):
    assert {local_name(c) for c in profile.concrete_classes()} == CONCRETE
    assert len(list(profile.graph.subject_objects(RDFS.subClassOf))) == 11
    assert [local_name(c) for c in profile.inheritance_chain(profile.cim.PowerTransformer)] == [
        'IdentifiedObject', 'PowerSystemResource', 'Equipment', 'ConductingEquipment', 'PowerTransformer']


@pytest.mark.parametrize('name,count', [('PhaseCode', 26), ('WindingConnection', 7), ('TransformerControlMode', 2)])
def test_enumerations(profile, name, count):
    assert len(profile.enum_values(profile.cim[name])) == count


def test_properties(profile):
    props = list(profile.graph.subjects(RDFS.domain))
    associations = [p for p in props if profile.property_kind(p) == 'association']
    assert len(props) == 52
    assert len(associations) == 10
    for prop in associations:
        inverse = profile.graph.value(prop, CIMS.inverseRoleName)
        assert inverse in associations
        assert (inverse, CIMS.inverseRoleName, prop) in profile.graph


def test_health():
    assert create_app().test_client().get('/health').get_json() == {'status': 'ok'}


def test_upload_and_snippets(monkeypatch, tmp_path):
    monkeypatch.setattr(store, 'PROFILE_FILE', tmp_path / 'profile.rdf')
    monkeypatch.setattr(store, 'STORAGE', tmp_path)
    monkeypatch.setattr(store, 'profile', CIMProfile())
    client = create_app().test_client()
    with PROFILE.open('rb') as source:
        result = client.post('/profiles', data={'file': (source, PROFILE.name)})
    assert result.status_code == 200, result.data
    result = client.get('/profiles/snippets')
    assert result.status_code == 200
    root = ET.fromstring(result.data)
    assert len(root) == 5
    assert {node.tag.split('}')[-1] for node in root} == CONCRETE
