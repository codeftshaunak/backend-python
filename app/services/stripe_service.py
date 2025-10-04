import stripe
from typing import Dict, Any, Optional
from app.core.config import settings
from app.core.logging import logger

# Initialize Stripe
stripe.api_key = settings.STRIPE_SECRET_KEY

class StripeService:

    @staticmethod
    async def create_customer(email: str, name: str, metadata: Optional[Dict] = None) -> Dict[str, Any]:
        """Create a new Stripe customer"""
        try:
            customer = stripe.Customer.create(
                email=email,
                name=name,
                metadata=metadata or {}
            )
            logger.info(f"Stripe customer created: {customer.id}")
            return {"success": True, "customer": customer}
        except stripe.error.StripeError as e:
            logger.error(f"Stripe customer creation failed: {e}")
            return {"success": False, "error": str(e)}

    @staticmethod
    async def create_payment_intent(
        amount: int,
        currency: str = "usd",
        customer_id: str = None,
        metadata: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """Create a payment intent"""
        try:
            payment_intent = stripe.PaymentIntent.create(
                amount=amount,  # Amount in cents
                currency=currency,
                customer=customer_id,
                metadata=metadata or {},
                automatic_payment_methods={'enabled': True}
            )
            logger.info(f"Payment intent created: {payment_intent.id}")
            return {"success": True, "payment_intent": payment_intent}
        except stripe.error.StripeError as e:
            logger.error(f"Payment intent creation failed: {e}")
            return {"success": False, "error": str(e)}

    @staticmethod
    async def confirm_payment_intent(payment_intent_id: str) -> Dict[str, Any]:
        """Confirm a payment intent"""
        try:
            payment_intent = stripe.PaymentIntent.confirm(payment_intent_id)
            logger.info(f"Payment intent confirmed: {payment_intent_id}")
            return {"success": True, "payment_intent": payment_intent}
        except stripe.error.StripeError as e:
            logger.error(f"Payment intent confirmation failed: {e}")
            return {"success": False, "error": str(e)}

    @staticmethod
    async def create_setup_intent(customer_id: str) -> Dict[str, Any]:
        """Create a setup intent for saving payment methods"""
        try:
            setup_intent = stripe.SetupIntent.create(
                customer=customer_id,
                payment_method_types=['card']
            )
            logger.info(f"Setup intent created: {setup_intent.id}")
            return {"success": True, "setup_intent": setup_intent}
        except stripe.error.StripeError as e:
            logger.error(f"Setup intent creation failed: {e}")
            return {"success": False, "error": str(e)}

    @staticmethod
    async def get_payment_methods(customer_id: str) -> Dict[str, Any]:
        """Get customer's saved payment methods"""
        try:
            payment_methods = stripe.PaymentMethod.list(
                customer=customer_id,
                type="card"
            )
            logger.info(f"Retrieved payment methods for customer: {customer_id}")
            return {"success": True, "payment_methods": payment_methods}
        except stripe.error.StripeError as e:
            logger.error(f"Failed to retrieve payment methods: {e}")
            return {"success": False, "error": str(e)}

    @staticmethod
    async def create_connected_account(
        country: str,
        type: str = "express",
        email: str = None
    ) -> Dict[str, Any]:
        """Create a connected account for freelancers"""
        try:
            account = stripe.Account.create(
                type=type,
                country=country,
                email=email
            )
            logger.info(f"Connected account created: {account.id}")
            return {"success": True, "account": account}
        except stripe.error.StripeError as e:
            logger.error(f"Connected account creation failed: {e}")
            return {"success": False, "error": str(e)}

    @staticmethod
    async def create_account_link(account_id: str, refresh_url: str, return_url: str) -> Dict[str, Any]:
        """Create account link for onboarding"""
        try:
            account_link = stripe.AccountLink.create(
                account=account_id,
                refresh_url=refresh_url,
                return_url=return_url,
                type="account_onboarding"
            )
            logger.info(f"Account link created for: {account_id}")
            return {"success": True, "account_link": account_link}
        except stripe.error.StripeError as e:
            logger.error(f"Account link creation failed: {e}")
            return {"success": False, "error": str(e)}

    @staticmethod
    async def create_transfer(
        amount: int,
        destination: str,
        currency: str = "usd",
        metadata: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """Transfer money to connected account"""
        try:
            transfer = stripe.Transfer.create(
                amount=amount,
                currency=currency,
                destination=destination,
                metadata=metadata or {}
            )
            logger.info(f"Transfer created: {transfer.id}")
            return {"success": True, "transfer": transfer}
        except stripe.error.StripeError as e:
            logger.error(f"Transfer creation failed: {e}")
            return {"success": False, "error": str(e)}

    @staticmethod
    async def retrieve_balance() -> Dict[str, Any]:
        """Get account balance"""
        try:
            balance = stripe.Balance.retrieve()
            logger.info("Balance retrieved successfully")
            return {"success": True, "balance": balance}
        except stripe.error.StripeError as e:
            logger.error(f"Balance retrieval failed: {e}")
            return {"success": False, "error": str(e)}

    @staticmethod
    async def handle_webhook(payload: str, sig_header: str, endpoint_secret: str) -> Dict[str, Any]:
        """Handle Stripe webhook events"""
        try:
            event = stripe.Webhook.construct_event(
                payload, sig_header, endpoint_secret
            )
            logger.info(f"Webhook event received: {event['type']}")
            return {"success": True, "event": event}
        except ValueError as e:
            logger.error(f"Invalid payload: {e}")
            return {"success": False, "error": "Invalid payload"}
        except stripe.error.SignatureVerificationError as e:
            logger.error(f"Invalid signature: {e}")
            return {"success": False, "error": "Invalid signature"}

# Global instance
stripe_service = StripeService()