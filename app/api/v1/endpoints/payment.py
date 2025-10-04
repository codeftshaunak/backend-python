from fastapi import APIRouter, HTTPException, status, Depends
from app.schemas.payment import (
    PaymentCreate, PaymentIntent, SetupIntent, TransferCreate,
    ConnectedAccount, AccountLink, PaymentResponse, BalanceResponse
)
from app.models.payment import PaymentModel, UserBalanceModel
from app.services.stripe_service import stripe_service
from app.core.security import get_current_user
from app.core.logging import logger

router = APIRouter()

@router.post("/create-payment-intent")
async def create_payment_intent(
    payment_data: PaymentIntent,
    current_user: dict = Depends(get_current_user)
):
    """Create a Stripe payment intent"""
    try:
        # Convert amount to cents for Stripe
        amount_cents = int(payment_data.amount * 100)

        result = await stripe_service.create_payment_intent(
            amount=amount_cents,
            currency=payment_data.currency,
            metadata=payment_data.metadata
        )

        if not result["success"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result["error"]
            )

        # Save payment record
        payment_record = await PaymentModel.create_payment({
            "user_id": current_user["id"],
            "stripe_payment_intent_id": result["payment_intent"]["id"],
            "amount": payment_data.amount,
            "currency": payment_data.currency,
            "payment_status": "pending"
        })

        logger.info(f"Payment intent created: {result['payment_intent']['id']}")
        return {
            "success": True,
            "client_secret": result["payment_intent"]["client_secret"],
            "payment_intent_id": result["payment_intent"]["id"]
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Create payment intent failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create payment intent"
        )

@router.post("/save-payment-method")
async def save_payment_method(
    setup_data: SetupIntent,
    current_user: dict = Depends(get_current_user)
):
    """Create setup intent for saving payment methods"""
    try:
        result = await stripe_service.create_setup_intent(setup_data.customer_id)

        if not result["success"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result["error"]
            )

        logger.info(f"Setup intent created for user: {current_user['id']}")
        return {
            "success": True,
            "client_secret": result["setup_intent"]["client_secret"]
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Save payment method failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to save payment method"
        )

@router.get("/payment-methods")
async def get_payment_methods(
    customer_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Get user's saved payment methods"""
    try:
        result = await stripe_service.get_payment_methods(customer_id)

        if not result["success"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result["error"]
            )

        return {
            "success": True,
            "payment_methods": result["payment_methods"]["data"]
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get payment methods failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get payment methods"
        )

@router.post("/create-connected-account")
async def create_connected_account(
    account_data: ConnectedAccount,
    current_user: dict = Depends(get_current_user)
):
    """Create Stripe connected account for freelancers"""
    try:
        result = await stripe_service.create_connected_account(
            country=account_data.country,
            type=account_data.type,
            email=account_data.email
        )

        if not result["success"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result["error"]
            )

        # Save account ID to user profile
        from app.models.user import UserModel
        await UserModel.update_by_id(
            current_user["id"],
            {"stripe_account_id": result["account"]["id"]}
        )

        logger.info(f"Connected account created for user: {current_user['id']}")
        return {
            "success": True,
            "account_id": result["account"]["id"]
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Create connected account failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create connected account"
        )

@router.post("/create-account-link")
async def create_account_link(
    link_data: AccountLink,
    current_user: dict = Depends(get_current_user)
):
    """Create account link for onboarding"""
    try:
        result = await stripe_service.create_account_link(
            account_id=link_data.account_id,
            refresh_url=link_data.refresh_url,
            return_url=link_data.return_url
        )

        if not result["success"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result["error"]
            )

        return {
            "success": True,
            "url": result["account_link"]["url"]
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Create account link failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create account link"
        )

@router.post("/transfer")
async def create_transfer(
    transfer_data: TransferCreate,
    current_user: dict = Depends(get_current_user)
):
    """Transfer money to connected account"""
    try:
        # Convert amount to cents
        amount_cents = int(transfer_data.amount * 100)

        result = await stripe_service.create_transfer(
            amount=amount_cents,
            destination=transfer_data.destination_account,
            currency=transfer_data.currency,
            metadata=transfer_data.metadata
        )

        if not result["success"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result["error"]
            )

        # Record transfer
        await PaymentModel.create_payment({
            "user_id": current_user["id"],
            "stripe_transfer_id": result["transfer"]["id"],
            "amount": transfer_data.amount,
            "currency": transfer_data.currency,
            "payment_type": "transfer",
            "payment_status": "completed"
        })

        logger.info(f"Transfer created: {result['transfer']['id']}")
        return {
            "success": True,
            "transfer_id": result["transfer"]["id"]
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Transfer failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Transfer failed"
        )

@router.get("/balance", response_model=BalanceResponse)
async def get_user_balance(current_user: dict = Depends(get_current_user)):
    """Get user balance"""
    try:
        balance = await UserBalanceModel.get_or_create_balance(current_user["id"])

        return BalanceResponse(
            available_balance=balance["available_balance"],
            pending_balance=balance["pending_balance"],
            total_earned=balance["total_earned"],
            total_withdrawn=balance["total_withdrawn"]
        )

    except Exception as e:
        logger.error(f"Get balance failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get balance"
        )

@router.get("/transactions")
async def get_user_transactions(current_user: dict = Depends(get_current_user)):
    """Get user payment transactions"""
    try:
        transactions = await PaymentModel.get_user_payments(current_user["id"])

        # Format transactions for response
        formatted_transactions = []
        for transaction in transactions:
            formatted_transactions.append({
                "id": str(transaction["_id"]),
                "amount": transaction["amount"],
                "currency": transaction["currency"],
                "status": transaction["payment_status"],
                "type": transaction.get("payment_type", "payment"),
                "created_at": transaction["created_at"].isoformat()
            })

        return {
            "success": True,
            "transactions": formatted_transactions
        }

    except Exception as e:
        logger.error(f"Get transactions failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get transactions"
        )