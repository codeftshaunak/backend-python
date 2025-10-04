from typing import Optional, Dict, Any, List
from app.models.base import BaseModel

class PaymentModel(BaseModel):
    collection_name = "payments"

    @classmethod
    async def create_payment(cls, payment_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new payment record"""
        payment_data.update({
            "payment_status": payment_data.get("payment_status", "pending")
        })
        return await cls.create(payment_data)

    @classmethod
    async def update_payment_status(cls, payment_id: str, status: str, transaction_id: str = None) -> bool:
        """Update payment status"""
        update_data = {"payment_status": status}
        if transaction_id:
            update_data["transaction_id"] = transaction_id
        return await cls.update_by_id(payment_id, update_data)

    @classmethod
    async def get_user_payments(cls, user_id: str, payment_type: str = None) -> List[Dict[str, Any]]:
        """Get payments for a user"""
        filter_dict = {
            "$or": [
                {"client_id": user_id},
                {"freelancer_id": user_id}
            ]
        }
        if payment_type:
            filter_dict["payment_type"] = payment_type

        return await cls.find_many(filter_dict, sort={"created_at": -1})

    @classmethod
    async def get_pending_payments(cls) -> List[Dict[str, Any]]:
        """Get all pending payments"""
        return await cls.find_many({"payment_status": "pending"})


class UserBalanceModel(BaseModel):
    collection_name = "user_balances"

    @classmethod
    async def get_or_create_balance(cls, user_id: str) -> Dict[str, Any]:
        """Get or create user balance"""
        balance = await cls.find_one({"user_id": user_id})
        if not balance:
            balance = await cls.create({
                "user_id": user_id,
                "available_balance": 0.0,
                "pending_balance": 0.0,
                "total_earned": 0.0,
                "total_withdrawn": 0.0
            })
        return balance

    @classmethod
    async def update_balance(
        cls,
        user_id: str,
        available_amount: float = 0,
        pending_amount: float = 0,
        earned_amount: float = 0,
        withdrawn_amount: float = 0
    ) -> bool:
        """Update user balance"""
        balance = await cls.get_or_create_balance(user_id)

        new_data = {
            "available_balance": balance["available_balance"] + available_amount,
            "pending_balance": balance["pending_balance"] + pending_amount,
            "total_earned": balance["total_earned"] + earned_amount,
            "total_withdrawn": balance["total_withdrawn"] + withdrawn_amount
        }

        return await cls.update_by_id(str(balance["_id"]), new_data)