from database.db import DBManager

class FinanceService:
    """
    Handles financial calculations for the studio.
    """

    @staticmethod
    def get_teacher_balance(teacher_id: int) -> dict:
        """
        Calculates financial status for a specific teacher.
        Returns: {total_fees, total_paid, debt}
        """
        # 1. Calculate Total Fees (from Classes)
        # Only count 'completed' or 'scheduled' classes? 
        # Usually, if it's booked, they owe it unless cancelled.
        query_fees = """
            SELECT SUM(fee) as total 
            FROM classes 
            WHERE teacher_id = ? AND status != 'cancelled'
        """
        res_fees = DBManager.fetch_one(query_fees, (teacher_id,))
        total_fees = res_fees['total'] if res_fees and res_fees['total'] else 0

        # 2. Calculate Total Payments
        query_paid = """
            SELECT SUM(amount) as total 
            FROM payments 
            WHERE teacher_id = ?
        """
        res_paid = DBManager.fetch_one(query_paid, (teacher_id,))
        total_paid = res_paid['total'] if res_paid and res_paid['total'] else 0

        return {
            "total_fees": total_fees,
            "total_paid": total_paid,
            "debt": total_fees - total_paid
        }

    @staticmethod
    def get_all_balances() -> list:
        """
        Returns a list of all teachers with their financial status.
        """
        teachers = DBManager.fetch_all("SELECT id, name, phone FROM teachers ORDER BY name")
        results = []
        
        for t in teachers:
            balance = FinanceService.get_teacher_balance(t['id'])
            t_data = dict(t)
            t_data.update(balance)
            results.append(t_data)
            
        return results

    @staticmethod
    def record_payment(teacher_id: int, amount: int, method: str, notes: str) -> bool:
        """Records a new payment."""
        query = """
            INSERT INTO payments (teacher_id, amount, payment_method, notes, payment_date)
            VALUES (?, ?, ?, ?, DATE('now'))
        """
        return DBManager.execute_query(query, (teacher_id, amount, method, notes))