from core.scoring import calculate_risk

def make_risk(title, domain, owner, likelihood, impact, effectiveness, treatment, status, notes):
    scores=calculate_risk(int(likelihood),int(impact),int(effectiveness))
    return {"title":title,"domain":domain,"owner":owner,"likelihood":int(likelihood),"impact":int(impact),
      "control_effectiveness":int(effectiveness),"inherent_score":scores["inherent_score"],
      "residual_score":scores["residual_score"],"treatment":treatment,"status":status,"notes":notes,
      "inherent_band":scores["inherent_band"],"residual_band":scores["residual_band"]}
