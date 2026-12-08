# email_service.py
import os
import resend
resend.api_key = os.getenv("RESEND_API_KEY", "")
async def send_verification_email(to_email: str, token: str):
    """Send email verification link"""
    verify_url = f"http://localhost:8000/verify?token={token}"
    try:
        email = await resend.Emails.send_async({
            "from": "MoodTracker <sabharishrajgk@gmail.com>",  
            "to": [to_email],                               
            "subject": "Verify Your MoodTracker Account",
            "html": f"""
                <div style="font-family: sans-serif; max-width: 600px; margin: 0 auto;">
                    <h2>Welcome to MoodTracker! </h2>
                    <p>Please verify your email by clicking the button below:</p>
                    <a href="{verify_url}" 
                       style="display: inline-block; padding: 12px 24px; 
                              background-color: #6366f1; color: white; 
                              text-decoration: none; border-radius: 6px;
                              font-weight: bold;">
                        Verify Email
                    </a>
                    <p style="margin-top: 20px; color: #666; font-size: 14px;">
                        Or copy this link:<br>
                        <code>{verify_url}</code>
                    </p>
                    <p style="color: #999; font-size: 12px; margin-top: 30px;">
                        This link expires in 24 hours. If you didn't create an account, ignore this email.
                    </p>
                </div>
            """
        })
        return {"status": "sent", "email_id": email.get("id")}
        
    except Exception as e:
        print(f"Failed to send email: {str(e)}")
async def send_reset_password_email(to_email: str, token: str):
    """Send password reset link"""
    reset_url = f"http://localhost:8000/reset-password?token={token}"
    
    try:
        email = await resend.Emails.send_async({
            "from": "MoodTracker <sabharishrajgk@gmail.com>",  
            "to": [to_email],                               
            "subject": "Reset Your Password",
            "html": f"""
                <div style="font-family: sans-serif; max-width: 600px; margin: 0 auto;">
                    <h2>Password Reset Request</h2>
                    <p>Click below to reset your password:</p>
                    <a href="{reset_url}" 
                       style="display: inline-block; padding: 12px 24px; 
                              background-color: #ef4444; color: white; 
                              text-decoration: none; border-radius: 6px;
                              font-weight: bold;">
                        Reset Password
                    </a>
                    <p style="margin-top: 20px; color: #666; font-size: 14px;">
                        Link expires in <strong>1 hour</strong>.
                    </p>
                </div>
            """
        })
        return {"status": "sent", "email_id": email.get("id")}
    except Exception as e:
        print(f"Failed to send reset email: {str(e)}")
