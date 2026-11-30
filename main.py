from sm1413.financial_goals import validate_financial_goal

if __name__ == "__main__":

    print("=" * 60)
    print("       FINANCIAL INVESTMENT ASSISTANT")
    print("=" * 60)
    print("US28 - Financial Goal Validation")
    print()

    try:
        result = validate_financial_goal(
            target_amount=10000,
            current_savings=2000,
            duration_months=24,
            priority="high"
        )

        print(f"Target Amount: £{result['target_amount']:,.2f}")
        print(f"Current Savings: £{result['current_savings']:,.2f}")
        print(f"Duration: {result['duration_months']} months")
        print(f"Priority: {result['priority'].title()}")
        print(f"Classification: {result['classification']}")
        print(f"Goal Status: {result['status']}")
        print(f"Remaining Amount: £{result['remaining_amount']:,.2f}")

    except ValueError as error:
        print(f"Validation Error: {error}")

    print("=" * 60)
