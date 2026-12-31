from core.scoring import classify_ai_risk

def assess_ai_system(name, owner, purpose, use_case, data_sensitivity, autonomy, impact, exposure, status, controls):
    score,tier=classify_ai_risk(int(impact),int(exposure),autonomy,data_sensitivity)
    return {"name":name,"owner":owner,"purpose":purpose,"use_case":use_case,
      "data_sensitivity":data_sensitivity,"autonomy":autonomy,"impact":int(impact),"exposure":int(exposure),
      "risk_score":score,"tier":tier,"status":status,"controls":controls}
