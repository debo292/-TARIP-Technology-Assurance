import pytest
from core.assurance import build_control_record

CONTROL={"control_id":"IAM-01","control_name":"Access review","domain":"IAM"}

def test_builds_workpaper():
    r=build_control_record(CONTROL,"Q3 2026",10,"Effective","Partially effective",
      "Review inspected","Two late removals","Two exceptions exceeded SLA","AB")
    assert r["control_id"]=="IAM-01"
    assert r["status"]=="Pending independent review"

def test_requires_rationale():
    with pytest.raises(ValueError):
        build_control_record(CONTROL,"Q3",1,"Effective","Effective","","","","")
