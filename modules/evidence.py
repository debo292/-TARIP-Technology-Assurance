from core.evidence import evidence_snippets
from core.ai_engine import analyse_with_openai

def rule_assessment(text, control):
    terms = [x.strip() for x in str(control.get("control_name","")).replace("/"," ").split()]
    domain_terms = {
      "IAM":["access","privileged","account","review","termination","approval","mfa"],
      "Change Management":["change","approval","testing","emergency","deployment"],
      "Vulnerability Management":["critical","high","overdue","vulnerability","remediation"],
      "Patch Management":["patch","deployment","compliance","overdue"],
      "Backup and Recovery":["backup","restore","replication","retention"],
      "Security Monitoring":["alert","siem","logging","incident","escalation"],
      "Third-Party Risk":["supplier","vendor","third-party","assessment","soc report"],
      "Cloud Security":["public","encryption","cloud","administrator","logging"]
    }
    terms += domain_terms.get(str(control.get("domain","")),[])
    snippets=evidence_snippets(text,terms)
    return {
      "summary":"Rule-assisted evidence triage completed. Keyword matches are indicators for auditor attention, not findings.",
      "evidence_observed":snippets,
      "potential_gaps":["Automated keyword matching cannot establish evidence completeness, authenticity or control effectiveness."],
      "follow_up_questions":["Is the evidence population complete and reconciled to an authoritative source?","Are approvals and timestamps independently verifiable?","Were exceptions remediated within approved timelines?"],
      "auditor_actions":["Validate each excerpt against the original source.","Obtain missing population and approval evidence.","Document sampling methodology and independently conclude on effectiveness."],
      "limitations":["Rule-assisted mode uses keyword matching; it is not an AI model."]
    }
