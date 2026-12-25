"""Generate deterministic synthetic customer utterances and a disjoint golden set."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

EXAMPLES = {
"order_status": [
("Where is my order right now?", "Mera order abhi kahan hai?"),
("Can you check the status of my parcel?", "Mera parcel ka status check kar dein."),
("Please track my purchase", "Meri shopping track kar dein please."),
("Has my package been dispatched yet?", "Mera package dispatch hua ya nahi?"),
("I need an update on my order", "Order ka update chahiye mujhe."),
("What is happening with my shipment?", "Meri shipment ka kya scene hai?"),
("Could you tell me my order progress", "Order ki progress bata sakte hain?"),
("Check my order details please", "Mere order ki details check karein please."),
("Where's my parcel", "Mera parsal kahan hai?"),
("Track krdo mera order", "Mera order track krdo."),
("Order ka status btao", "Order status bta dein."),
("Any update on my package", "Package ka koi update hai?"),
],
"delivery_delay": [
("My delivery is late", "Meri delivery late ho gayi hai."),
("The parcel has not arrived on time", "Parcel time pe nahi aya."),
("Courier is taking too long", "Courier bohat dair laga raha hai."),
("My order is delayed, please help", "Mera order delay hai, help karein."),
("It has been days and no delivery", "Kayi din ho gaye delivery nahi hui."),
("Why is my shipment late?", "Meri shipment late kyun hai?"),
("The delivery date passed already", "Delivery ki date guzar chuki hai."),
("Package still hasn't shown up", "Package abhi tak nahi pohancha."),
("Delivery bohat late hai", "Delivery bohat late ho rahi hai."),
("Parcel abhi tak nahi mila", "Parcel abhi tak receive nahi hua."),
("Order dair se aa raha hai", "Order late aa raha hai."),
("Courier ka wait kar raha hun", "Courier ka wait kar rahi hun."),
],
"cancellation": [
("I want to cancel my order", "Mujhe apna order cancel karna hai."),
("Please stop this purchase", "Please meri purchase rok dein."),
("Can I cancel before it ships?", "Ship hone se pehle cancel kar sakta hun?"),
("Cancel the order I placed", "Jo order diya tha woh cancel kar dein."),
("I changed my mind, cancel it", "Mera irada badal gaya, cancel kar dein."),
("How do I request cancellation?", "Cancellation ki request kaise karun?"),
("Do not dispatch my parcel", "Mera parcel dispatch mat karein."),
("Please cancel this order today", "Aaj mera order cancel kar dein please."),
("Order cancel krna hai", "Order cancel karwana hai."),
("Meri booking khatam kar dein", "Mera order rok dein please."),
("Cancel my order asap", "Mera order jald cancel kar dein."),
("Is cancellation possible now", "Abhi cancellation ho sakti hai?"),
],
"return": [
("How can I return this item?", "Yeh item wapas kaise karun?"),
("I need to send the product back", "Mujhe product wapas bhejna hai."),
("What is your return process?", "Return ka process kya hai?"),
("Can I return an unused purchase?", "Unused cheez return kar sakta hun?"),
("I would like to request a return", "Mujhe return request deni hai."),
("Where do I start a product return?", "Product return kahan se start karun?"),
("The size doesn't fit, can I return it?", "Size fit nahi aya, return kar sakta hun?"),
("Please guide me on returning my order", "Order wapas karne ka tareeqa bata dein."),
("Return karna hai mujhe", "Item wapis bhejna hai."),
("Product wapas ho sakta hai?", "Return possible hai kya?"),
("Return policy kya hai", "Is product ko return karna chahta hun."),
("How to send this back", "Yeh cheez wapis bhejni hai."),
],
"refund": [
("When will my refund arrive?", "Mera refund kab milega?"),
("I have not received my money back", "Mere paise wapas nahi aye."),
("Please check my refund status", "Mere refund ka status check karein."),
("How long does a refund take?", "Refund mein kitna time lagta hai?"),
("I want a refund for this order", "Is order ka refund chahiye."),
("Refund has not shown in my account", "Refund account mein abhi tak nahi aya."),
("Can you explain your refund process?", "Refund ka process samjha dein."),
("My payment was returned? Need refund help", "Refund ke bare mein help chahiye."),
("Refund kab tak ayega", "Mera paisa wapis kab hoga?"),
("Paise wapas nahi mile", "Refund abhi tak nahi mila."),
("Refund status batao please", "Mere refund ka pata kar dein."),
("Mujhe payment refund chahiye", "Payment wapas chahiye mujhe."),
],
"damaged_item": [
("My item arrived broken", "Mera item toota hua aya."),
("The product is damaged", "Product kharab aya hai."),
("I received a cracked mug", "Mug mein crack hai, mujhe damaged mila."),
("The package was damaged on arrival", "Parcel damage halat mein aya."),
("This device does not work and looks damaged", "Device kharab hai aur damaged lag raha hai."),
("The item is defective, what should I do?", "Item faulty hai, ab kya karun?"),
("I want to report a damaged delivery", "Damaged delivery ki complaint karni hai."),
("Parts are missing and the box is crushed", "Box daba hua hai aur parts missing hain."),
("Mera saman toot gaya hai", "Product damage condition mein mila."),
("Kharab cheez mili hai mujhe", "Item sahi nahi, damaged aya hai."),
("Parcel ke andar item damage tha", "Mera item toot phoot gaya hai."),
("Defective product receive hua", "Mujhe defective item mila hai."),
],
"other": [
("What are your store hours?", "Aapke store timings kya hain?"),
("Do you sell gift cards?", "Gift card available hai?"),
("Can someone help me choose a product?", "Product choose karne mein madad karein."),
("I have a question about my account", "Account ke bare mein sawal hai."),
("How do I contact your team?", "Team se rabta kaise karun?"),
("Can I speak to a representative?", "Kisi representative se baat karni hai."),
("Do you offer discounts?", "Koi discount mil sakta hai?"),
("I need help with something else", "Mujhe ek aur cheez mein help chahiye."),
("Aap kya products bechte hain", "Mujhe madad chahiye."),
("Store ka contact number kya hai", "Contact details share karein."),
("Tell me about your products", "Kya aap offer karte hain?"),
("Hello, I have a question", "Salam, aik sawal hai."),
],
}
SENTIMENTS = {
"positive": ["Thanks, that would be great", "Shukriya, bohat meherbani", "Really appreciate your help", "Bohat acha, thank you"],
"neutral": ["Please let me know", "Meherbani karke bata dein", "I need some information", "Bas maloomat chahiye"],
"negative": ["This is frustrating and unacceptable", "Yeh bohat pareshan kun hai", "I am upset about this", "Main is baat se naraz hun"],
}


def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=["text", "intent", "sentiment", "language"])
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    rows = []
    for intent, pairs in EXAMPLES.items():
        for sentiment_index, (sentiment, suffixes) in enumerate(SENTIMENTS.items()):
            for i, pair in enumerate(pairs[:8]):
                language_index = (i + sentiment_index) % 2
                base = pair[language_index]
                suffix = suffixes[i % len(suffixes)]
                rows.append({"text": f"{base} {suffix}", "intent": intent, "sentiment": sentiment, "language": "english" if language_index == 0 else "roman_urdu"})
    write_csv(ROOT / "data" / "synthetic_messages.csv", rows)
    golden = [
        ("Any news about checkout reference 443 since yesterday?", "order_status", "neutral"),
        ("The courier has not scanned my consignment yet.", "order_status", "neutral"),
        ("Could someone check how far the package has travelled?", "order_status", "neutral"),
        ("Tracking page se kafi madad mili, shukriya.", "order_status", "positive"),
        ("The courier promised Tuesday, but nobody arrived.", "delivery_delay", "negative"),
        ("How much longer will my delivery take?", "delivery_delay", "neutral"),
        ("Rider ab tak darwazay par nahi aya.", "delivery_delay", "negative"),
        ("Meherbani, aik hafta se parcel ka intezar hai.", "delivery_delay", "negative"),
        ("Please retract my purchase before it leaves the warehouse.", "cancellation", "neutral"),
        ("Don't send the item; I have changed my mind.", "cancellation", "neutral"),
        ("Is booking ko wapas lena hai, ghalti se place hui.", "cancellation", "negative"),
        ("Cancel request ka tareeqa samajh aa gaya, thanks.", "cancellation", "positive"),
        ("I would prefer a larger size; is an exchange possible?", "return", "neutral"),
        ("May I ship this product back to your warehouse?", "return", "neutral"),
        ("Label bhej dein, kapray fit nahi aaye.", "return", "negative"),
        ("Unopened packing hai, wapis karne ka tareeqa bata dein.", "return", "neutral"),
        ("How long until the amount reflects in my balance?", "refund", "neutral"),
        ("Raqam account mein wapas kab dikhegi?", "refund", "neutral"),
        ("Still waiting for the payment reversal from last week.", "refund", "negative"),
        ("Paise ki wapsi ka koi waqt maloom hai?", "refund", "neutral"),
        ("The battery compartment has a burn mark; I'm worried.", "damaged_item", "negative"),
        ("My shirt has a tear along the seam.", "damaged_item", "negative"),
        ("Switch is faulty and the lamp will not power up.", "damaged_item", "negative"),
        ("Parcel opened karte hi display pe crack dekha.", "damaged_item", "negative"),
        ("Please update the spelling of my profile address.", "other", "neutral"),
        ("Can you add gift wrap to this present? Thanks!", "other", "positive"),
        ("Do you have a loyalty program?", "other", "neutral"),
        ("Aap curtains ke kitne rang rakhte hain?", "other", "neutral"),
    ]
    eval_rows = [{"text": t, "intent": i, "sentiment": s} for t, i, s in golden]
    path = ROOT / "evaluation" / "golden_scenarios.csv"
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=["text", "intent", "sentiment"])
        writer.writeheader()
        writer.writerows(eval_rows)
    print(f"Wrote {len(rows)} training examples and {len(eval_rows)} disjoint golden scenarios")


if __name__ == "__main__":
    main()
