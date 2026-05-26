"""Seed the database with 3 demo experiments and realistic data."""
import asyncio
import math
import random
import uuid
from datetime import datetime, timedelta

from app.models.database import init_db, async_session, Experiment, TrainingLog, EvalResult, EvalSample

random.seed(42)

EXPERIMENTS = [
    {
        "name": "Baseline LoRA r=8",
        "description": "Conservative configuration with lower rank for faster training",
        "lora_r": 8, "lora_alpha": 16, "learning_rate": 2e-4,
        "num_epochs": 3, "batch_size": 4, "dataset_size": 1000,
        "total_steps": 200, "train_duration": 1847.3,
        "base_eval": {"bleu": 0.18, "rouge_l": 0.34, "bert": 0.58, "help": 2.1, "acc": 2.3, "tone": 2.8},
        "ft_eval": {"bleu": 0.31, "rouge_l": 0.52, "bert": 0.71, "help": 3.4, "acc": 3.1, "tone": 3.2},
        "loss_start": 2.5, "loss_end": 0.85, "loss_noise": 0.04,
    },
    {
        "name": "Optimized LoRA r=16",
        "description": "Best performing configuration with tuned hyperparameters",
        "lora_r": 16, "lora_alpha": 32, "learning_rate": 1e-4,
        "num_epochs": 3, "batch_size": 8, "dataset_size": 1000,
        "total_steps": 100, "train_duration": 2156.8,
        "base_eval": {"bleu": 0.18, "rouge_l": 0.34, "bert": 0.58, "help": 2.1, "acc": 2.3, "tone": 2.8},
        "ft_eval": {"bleu": 0.38, "rouge_l": 0.61, "bert": 0.78, "help": 4.2, "acc": 4.0, "tone": 4.1},
        "loss_start": 2.3, "loss_end": 0.62, "loss_noise": 0.025,
    },
    {
        "name": "Aggressive LR Experiment",
        "description": "Higher learning rate to test training stability boundaries",
        "lora_r": 16, "lora_alpha": 32, "learning_rate": 5e-4,
        "num_epochs": 5, "batch_size": 4, "dataset_size": 1000,
        "total_steps": 300, "train_duration": 3012.5,
        "base_eval": {"bleu": 0.18, "rouge_l": 0.34, "bert": 0.58, "help": 2.1, "acc": 2.3, "tone": 2.8},
        "ft_eval": {"bleu": 0.24, "rouge_l": 0.44, "bert": 0.65, "help": 2.8, "acc": 2.6, "tone": 2.7},
        "loss_start": 2.4, "loss_end": 1.05, "loss_noise": 0.08,
    },
]

EVAL_SAMPLES = [
    {"cat": "billing", "input": "I was charged twice for my subscription this month. Can you help?",
     "ref": "I apologize for the double charge. Let me review your account and process a refund for the duplicate payment within 3-5 business days.",
     "base": "Sorry about that. You should check your billing page.",
     "ft_good": "I sincerely apologize for the duplicate charge on your subscription. I can see the issue and I'll initiate a refund immediately. You should see it reflected in 3-5 business days. Is there anything else I can help with?",
     "ft_ok": "Sorry for the double charge. I'll look into getting that fixed for you. Check back in a few days.",
     "ft_bad": "I see you were charged twice. That can happen sometimes. You might want to check your bank statement."},
    {"cat": "refund", "input": "I returned my order 2 weeks ago but haven't received my refund yet.",
     "ref": "I understand your concern about the pending refund. Let me check the return status and expedite the refund process for you.",
     "base": "Refunds can take time to process. Please be patient.",
     "ft_good": "I understand how frustrating it must be to wait for your refund. Let me look up your return right away. I can see it was received at our warehouse, and I'll escalate the refund processing so you receive it within the next 48 hours.",
     "ft_ok": "I'll check on your refund status. It should have been processed by now so let me see what's going on.",
     "ft_bad": "Returns usually take 2-4 weeks. You should wait a bit longer."},
    {"cat": "shipping", "input": "My package hasn't arrived and the tracking says delivered. What should I do?",
     "ref": "I'm sorry about this situation. Let me investigate the delivery discrepancy and arrange either a reshipment or refund for you.",
     "base": "Check with your neighbors or local post office.",
     "ft_good": "I'm really sorry about this situation. A delivered status with no package is concerning. Let me file an investigation with the carrier right away. In the meantime, I'll arrange a replacement shipment at no additional cost to ensure you receive your order as soon as possible.",
     "ft_ok": "That's frustrating. I can look into the tracking details and help figure out what happened with your delivery.",
     "ft_bad": "The tracking shows delivered so it should be there. Check around your door."},
    {"cat": "account_access", "input": "I can't log into my account. It says my password is incorrect but I'm sure it's right.",
     "ref": "I understand the frustration. Let me help you regain access by sending a password reset link and verifying your account security.",
     "base": "Try resetting your password using the forgot password link.",
     "ft_good": "I understand how frustrating login issues can be. Let me help you right away. I'll send a secure password reset link to your registered email address. Once you reset your password, I'd also recommend enabling two-factor authentication for added security. Would you like me to walk you through that?",
     "ft_ok": "I can help with that. Let me send you a password reset link to your email on file.",
     "ft_bad": "Use the forgot password feature on the login page."},
    {"cat": "product_issue", "input": "The product I received is damaged. The screen has a crack on it.",
     "ref": "I'm very sorry about the damaged product. We'll arrange an immediate replacement and provide a prepaid return label for the damaged item.",
     "base": "Sorry to hear that. You can initiate a return through your account.",
     "ft_good": "I'm very sorry that your product arrived damaged. That's completely unacceptable and I want to make this right immediately. I'll arrange a replacement to be shipped today with priority delivery, and I'll email you a prepaid return label for the damaged item. You won't need to worry about any additional charges.",
     "ft_ok": "Sorry about the damaged product. I can set up a return and replacement for you. Let me get that started.",
     "ft_bad": "That's unfortunate. You should file a damage claim through our returns portal."},
    {"cat": "cancellation", "input": "I want to cancel my subscription but I can't find the option anywhere.",
     "ref": "I can help you cancel your subscription right away. I'll process the cancellation and confirm when it's complete, along with any final billing details.",
     "base": "You can cancel in your account settings under subscriptions.",
     "ft_good": "I'd be happy to help you with the cancellation. I can process it right now for you. Your subscription will remain active until the end of your current billing period, and you won't be charged again. I'll send a confirmation email with all the details. Before I proceed, is there anything we could do to improve your experience?",
     "ft_ok": "I can cancel your subscription for you. It will be effective at the end of your current billing cycle.",
     "ft_bad": "Go to account settings and look for the subscription section."},
    {"cat": "technical_support", "input": "The app keeps crashing whenever I try to upload a photo.",
     "ref": "I'm sorry about the crashes. Let me help troubleshoot this — first, let's try clearing the app cache, and if that doesn't work, I'll escalate to our technical team.",
     "base": "Try uninstalling and reinstalling the app.",
     "ft_good": "I'm sorry about the crashing issue. Let's troubleshoot this together. First, please try clearing the app cache: go to Settings > Apps > [App Name] > Clear Cache. If the issue persists, please make sure you're on the latest app version. If it still crashes after these steps, I'll create a priority support ticket with our engineering team and keep you updated.",
     "ft_ok": "Sorry about the crashes. Try clearing the app cache and updating to the latest version. Let me know if that helps.",
     "ft_bad": "Try updating the app or restarting your phone."},
    {"cat": "upgrade", "input": "What's the difference between the Basic and Pro plans?",
     "ref": "Great question! The Pro plan includes additional storage, priority support, advanced analytics, and team collaboration features. I can walk you through each benefit in detail.",
     "base": "The Pro plan has more features. Check our pricing page for details.",
     "ft_good": "Great question! Here's a quick comparison: The Basic plan includes 10GB storage and email support, while the Pro plan gives you 100GB storage, priority 24/7 support, advanced analytics dashboards, and team collaboration for up to 10 members. The Pro plan is $29/month compared to $9/month for Basic. Would you like me to set up a free trial of Pro so you can experience the difference?",
     "ft_ok": "The Pro plan offers more storage, priority support, and analytics features. I can provide more details on any specific feature you're interested in.",
     "ft_bad": "Pro has more features than Basic. You can compare them on the website."},
    {"cat": "billing", "input": "Why was my price increased without any notification?",
     "ref": "I understand your concern about the price change. Let me review your account for any applicable notices and explain the current pricing structure.",
     "base": "Prices may change from time to time. Check the terms of service.",
     "ft_good": "I completely understand your concern about the unexpected price change. Let me pull up your account to review this. I can see that a pricing update was applied. An email notification should have been sent 30 days prior — I apologize if you didn't receive it. Let me verify your email preferences and, as a goodwill gesture, I can apply the previous rate for an additional billing cycle while you review the changes.",
     "ft_ok": "I understand your frustration. Let me check your account to see when the price change was applied and whether a notification was sent.",
     "ft_bad": "Price increases happen periodically. It was likely mentioned in an email."},
    {"cat": "refund", "input": "I accidentally purchased the wrong item. Can I get a refund?",
     "ref": "Of course! I can process a refund for the incorrect purchase. If the item hasn't shipped yet, I'll cancel it immediately. If it has, I'll provide return instructions.",
     "base": "Check our refund policy on the website.",
     "ft_good": "Absolutely, I can help with that! Let me check the order status. If it hasn't shipped yet, I'll cancel it and process a full refund right away. If it's already on its way, I'll provide you with a free return shipping label and issue the refund as soon as we receive the item back. Would you also like help ordering the correct item?",
     "ft_ok": "I can help process a refund. Let me check if the item has shipped yet to determine the best approach.",
     "ft_bad": "You can return it within 30 days for a refund."},
    {"cat": "shipping", "input": "Can I change the shipping address for my order?",
     "ref": "I'll check if the order can still be modified. If it hasn't been shipped, I can update the address right away.",
     "base": "Once an order is placed, changes may not be possible.",
     "ft_good": "Let me check your order status right away! If it hasn't entered the shipping process yet, I can update the delivery address immediately. Could you please provide the new address? If it's already been dispatched, I'll contact the carrier to attempt a redirect. Either way, I'll make sure we find a solution for you.",
     "ft_ok": "I'll check if we can still update the shipping address on your order. What's the new address?",
     "ft_bad": "It depends on whether it's shipped. Check your order status."},
    {"cat": "account_access", "input": "Someone hacked my account and changed my email address.",
     "ref": "This is urgent and I'll help immediately. Let me verify your identity, secure the account, and restore your original email address.",
     "base": "You should contact us to verify your identity.",
     "ft_good": "I understand this is very concerning and I'm treating this as a priority security issue. Let me immediately secure your account by disabling access. To verify your identity, I'll need to confirm a few details: your original email address, the last 4 digits of the payment method on file, and your date of account creation. Once verified, I'll restore your email, reset all sessions, and enable additional security measures.",
     "ft_ok": "That's a serious concern. I'll help secure your account right away. I'll need to verify your identity first before making any changes.",
     "ft_bad": "Try using the account recovery option on our website."},
    {"cat": "product_issue", "input": "The color of the item I received doesn't match what was shown online.",
     "ref": "I apologize for the discrepancy. I'll arrange a return and replacement with the correct color, or process a full refund — whichever you prefer.",
     "base": "Colors may vary slightly from what's shown online.",
     "ft_good": "I'm sorry the color doesn't match what you expected. That's a valid concern and I want to make it right. I can offer you two options: 1) A free exchange for a different item or color, with a prepaid return label, or 2) A full refund processed immediately. Which would you prefer? I'll also flag this to our product team so we can improve our online images.",
     "ft_ok": "Sorry about that. I can arrange a return if the color isn't what you expected. Would you like an exchange or refund?",
     "ft_bad": "Screen colors can differ from the actual product. It's a known limitation."},
    {"cat": "cancellation", "input": "I cancelled my order but was still charged. Why?",
     "ref": "I apologize for the charge after cancellation. Let me investigate and process an immediate refund for the incorrect charge.",
     "base": "It might be a pending charge that will be reversed.",
     "ft_good": "I sincerely apologize for this billing error. Let me look into your account immediately. I can see the cancellation was processed but the charge wasn't reversed properly. I'm initiating a full refund right now which will appear in your account within 2-3 business days. I'll also send you a confirmation email with the refund details for your records.",
     "ft_ok": "I'm sorry about that. Let me check what happened with the charge and get the refund processed for you.",
     "ft_bad": "The charge might still be pending. It should reverse on its own."},
    {"cat": "technical_support", "input": "I'm getting an error message when trying to make a payment.",
     "ref": "Let me help troubleshoot the payment error. Can you share the error message? I'll also check our payment system status.",
     "base": "Try a different payment method or browser.",
     "ft_good": "I'm sorry you're having trouble with payments. Let me help troubleshoot this. First, could you share the exact error message you're seeing? In the meantime, I'll check our payment system status. Common fixes include: clearing your browser cache, trying a different browser, or verifying your card details. If it's a system-side issue, I can process the payment on my end.",
     "ft_ok": "Sorry about the payment error. What error message are you seeing? That will help me figure out what's going on.",
     "ft_bad": "Clear your cookies and try again."},
    {"cat": "upgrade", "input": "If I upgrade mid-cycle, do I get charged the full price or prorated?",
     "ref": "When upgrading mid-cycle, you'll only be charged the prorated difference for the remaining days. The full new price applies at the next renewal.",
     "base": "Check the billing FAQ for upgrade pricing details.",
     "ft_good": "Great question! When you upgrade mid-cycle, you only pay the prorated difference for the remaining days in your current billing period. For example, if you're halfway through the month, you'd pay roughly half the price difference between plans. The full new plan price kicks in at your next regular renewal date. Would you like me to calculate the exact prorated amount for your account?",
     "ft_ok": "You'd be charged a prorated amount for the rest of your current billing cycle, then the full price at renewal.",
     "ft_bad": "It's prorated. Check your account for details."},
    {"cat": "billing", "input": "I need an invoice for my company's accounting department.",
     "ref": "I'll generate and send the invoice to your email right away. Let me know if you need it in a specific format or with particular company details.",
     "base": "Invoices can be found in your account's billing section.",
     "ft_good": "I'd be happy to help with that! I can generate a detailed invoice and email it to you right away. Would you like me to include your company name and address on the invoice? If you need a specific format (PDF, CSV) or need to add a PO number or tax ID, just let me know and I'll customize it for your accounting team.",
     "ft_ok": "I can generate an invoice for you. I'll email it to the address on your account. Let me know if you need any specific details included.",
     "ft_bad": "You can download invoices from your billing page."},
    {"cat": "shipping", "input": "Do you offer international shipping to Japan?",
     "ref": "Yes, we ship to Japan! International shipping typically takes 7-14 business days. I can provide specific rates based on your order.",
     "base": "We ship to many countries. Check our shipping page.",
     "ft_good": "Yes, we absolutely ship to Japan! International delivery typically takes 7-14 business days depending on the shipping method you choose. Standard international shipping starts at $15, and express (3-5 days) is available at $35. All international orders include tracking. Would you like me to calculate the exact shipping cost for items in your cart?",
     "ft_ok": "Yes, we do ship to Japan. Delivery usually takes 7-14 business days. I can provide more details on shipping costs if you'd like.",
     "ft_bad": "Check our shipping page for a list of supported countries."},
    {"cat": "product_issue", "input": "The product stopped working after just one week of use.",
     "ref": "I'm sorry to hear about the malfunction. Since it's within our warranty period, I'll arrange a free replacement or repair immediately.",
     "base": "Check if it's still under warranty and file a claim.",
     "ft_good": "I'm very sorry to hear your product stopped working so soon. That's definitely not the quality we stand behind. Since it's well within our warranty period, I'd like to offer you a choice: I can send a brand new replacement with expedited shipping at no cost, or if you prefer, I can process a full refund. The replacement would arrive within 2-3 days. Which option works best for you?",
     "ft_ok": "Sorry about that. The product is within warranty so I can arrange a replacement or refund for you.",
     "ft_bad": "That shouldn't happen. Try resetting the device or checking the user manual."},
    {"cat": "account_access", "input": "How do I enable two-factor authentication on my account?",
     "ref": "I'll walk you through enabling 2FA. Go to Security Settings, select Two-Factor Authentication, and follow the prompts to set up your preferred verification method.",
     "base": "Go to your security settings.",
     "ft_good": "Great choice for securing your account! Here's how to enable 2FA: 1) Log in and go to Settings > Security, 2) Click 'Enable Two-Factor Authentication', 3) Choose your method — authenticator app (recommended) or SMS, 4) Scan the QR code with your authenticator app or enter your phone number, 5) Enter the verification code to confirm. I'd also recommend saving the backup recovery codes in a safe place. Need help with any of these steps?",
     "ft_ok": "Go to Settings > Security > Two-Factor Authentication to set it up. You can choose between an authenticator app or SMS verification.",
     "ft_bad": "It's in the security settings of your account."},
]


def generate_loss_curve(total_steps, start, end, noise_std, is_unstable=False):
    logs = []
    for step in range(1, total_steps + 1):
        t = step / total_steps
        if is_unstable:
            base = start * math.exp(-2.0 * t) + end * 0.6
            spike = 0.3 * math.sin(t * 15) * math.exp(-t)
            loss = base + spike + random.gauss(0, noise_std)
        else:
            loss = start * math.exp(-3.0 * t) + end * (1 - math.exp(-3.0 * t))
            loss += random.gauss(0, noise_std)
        loss = max(0.3, loss)

        epoch = (step / total_steps) * 3
        lr_peak = 2e-4
        if t < 0.05:
            lr = lr_peak * (t / 0.05)
        else:
            lr = lr_peak * 0.5 * (1 + math.cos(math.pi * (t - 0.05) / 0.95))

        logs.append({
            "step": step,
            "epoch": round(epoch, 3),
            "loss": round(loss, 4),
            "learning_rate": round(lr, 8),
            "grad_norm": round(random.uniform(0.5, 3.0), 3),
        })
    return logs


async def seed():
    await init_db()

    async with async_session() as session:
        existing = (await session.execute(Experiment.__table__.select())).fetchall()
        if existing:
            print(f"Database already has {len(existing)} experiments. Skipping seed.")
            return

    base_time = datetime.utcnow() - timedelta(days=3)

    async with async_session() as session:
        for i, cfg in enumerate(EXPERIMENTS):
            exp_id = str(uuid.uuid4())
            created = base_time + timedelta(days=i)

            exp = Experiment(
                id=exp_id,
                name=cfg["name"],
                description=cfg["description"],
                status="complete",
                base_model="mistralai/Mistral-7B-v0.1",
                dataset_name="bitext/customer-support-intent",
                dataset_size=cfg["dataset_size"],
                lora_r=cfg["lora_r"],
                lora_alpha=cfg["lora_alpha"],
                lora_dropout=0.05,
                learning_rate=cfg["learning_rate"],
                num_epochs=cfg["num_epochs"],
                batch_size=cfg["batch_size"],
                max_seq_length=512,
                warmup_steps=10,
                weight_decay=0.01,
                quantization="4bit",
                train_duration_seconds=cfg["train_duration"],
                created_at=created,
                completed_at=created + timedelta(seconds=cfg["train_duration"]),
            )
            session.add(exp)

            is_unstable = (i == 2)
            logs = generate_loss_curve(
                cfg["total_steps"], cfg["loss_start"], cfg["loss_end"],
                cfg["loss_noise"], is_unstable,
            )
            for log in logs:
                session.add(TrainingLog(
                    id=str(uuid.uuid4()), experiment_id=exp_id, **log,
                ))

            be = cfg["base_eval"]
            session.add(EvalResult(
                id=str(uuid.uuid4()), experiment_id=exp_id, model_type="base",
                bleu_score=be["bleu"], rouge_l_score=be["rouge_l"], bert_score_f1=be["bert"],
                judge_helpfulness=be["help"], judge_accuracy=be["acc"], judge_tone=be["tone"],
                judge_overall=round((be["help"] + be["acc"] + be["tone"]) / 3, 2),
                num_samples_evaluated=20,
            ))
            fe = cfg["ft_eval"]
            session.add(EvalResult(
                id=str(uuid.uuid4()), experiment_id=exp_id, model_type="finetuned",
                bleu_score=fe["bleu"], rouge_l_score=fe["rouge_l"], bert_score_f1=fe["bert"],
                judge_helpfulness=fe["help"], judge_accuracy=fe["acc"], judge_tone=fe["tone"],
                judge_overall=round((fe["help"] + fe["acc"] + fe["tone"]) / 3, 2),
                num_samples_evaluated=20,
            ))

            ft_key = "ft_good" if i == 1 else ("ft_ok" if i == 0 else "ft_bad")
            for sample in EVAL_SAMPLES:
                ft_output = sample[ft_key]
                if i == 1:
                    h, a, t = random.randint(4, 5), random.randint(3, 5), random.randint(4, 5)
                elif i == 0:
                    h, a, t = random.randint(3, 4), random.randint(2, 4), random.randint(3, 4)
                else:
                    h, a, t = random.randint(1, 3), random.randint(1, 3), random.randint(2, 3)

                session.add(EvalSample(
                    id=str(uuid.uuid4()), experiment_id=exp_id,
                    input_text=sample["input"], reference_output=sample["ref"],
                    base_model_output=sample["base"], finetuned_output=ft_output,
                    judge_helpfulness=h, judge_accuracy=a, judge_tone=t,
                    judge_overall=round((h + a + t) / 3, 2),
                    judge_reasoning=f"The fine-tuned response {'demonstrates strong understanding' if i == 1 else 'partially addresses' if i == 0 else 'inadequately handles'} the customer's concern.",
                    bleu=round(random.uniform(0.15, 0.45) if i == 1 else random.uniform(0.1, 0.35), 4),
                    rouge_l=round(random.uniform(0.4, 0.7) if i == 1 else random.uniform(0.25, 0.55), 4),
                    bert_score_f1=round(random.uniform(0.65, 0.85) if i == 1 else random.uniform(0.5, 0.72), 4),
                    category=sample["cat"],
                ))

        await session.commit()

    print(f"Seeded {len(EXPERIMENTS)} experiments with training logs, eval results, and {len(EVAL_SAMPLES)} samples each.")


if __name__ == "__main__":
    asyncio.run(seed())
