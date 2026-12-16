import json
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def handler(event, context):
    """Decision Lambda: pure in-house if-else logic to decide insurance payout."""
    print(f"Decision Lambda received event: {json.dumps(event)}")
    logger.info("Decision Lambda received event: %s", json.dumps(event))

    coverage = event.get("coverage_result", {})
    payout = event.get("payout_result", {})

    job_id = coverage.get("job_id") or payout.get("job_id", "")
    policy_number = coverage.get("policy_number") or payout.get("policy_number", "")

    covered = str(coverage.get("covered", "no")).lower()
    base_covered = str(coverage.get("base_procedure_covered", "no")).lower()
    consumables_covered = str(coverage.get("consumables_covered", "no")).lower()
    copay_pct = float(coverage.get("copay_from_insured_percentage", 0) or 0)

    base_paid = float(payout.get("base_procedure_amount_paid", 0) or 0)
    consumables_paid = float(payout.get("consumables_amount_paid", 0) or 0)

    if covered != "yes":
        pay_from_insurance = "no"
        insurance_payout_amount = 0.0
    else:
        eligible_base = base_paid if base_covered == "yes" else 0.0
        eligible_consumables = consumables_paid if consumables_covered == "yes" else 0.0
        eligible_total = eligible_base + eligible_consumables

        insurance_payout_amount = round(eligible_total * (1.0 - copay_pct / 100.0), 2)
        pay_from_insurance = "yes" if insurance_payout_amount > 0 else "no"

    result = {
        "job_id": job_id,
        "policy_number": policy_number,
        "pay_from_insurance": pay_from_insurance,
        "insurance_payout_amount": insurance_payout_amount,
    }

    print(f"Decision Lambda completed: {json.dumps(result)}")
    logger.info("Decision Lambda completed: %s", json.dumps(result))

    return result
