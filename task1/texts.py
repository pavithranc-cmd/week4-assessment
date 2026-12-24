"""The 5 texts whose tokens are counted (written for this assessment)."""
import json

SENTENCE = "My internet connection has been dropping every evening since Monday."

PARAGRAPH = (
    "Thank you for contacting BrightNet support. We are sorry that your connection has been "
    "dropping in the evenings. Our logs show that the router restarts itself between 7 pm and "
    "9 pm, which usually means that its firmware is out of date. Please keep the router switched "
    "on tonight so that we can install the update remotely. If the problem continues after "
    "tomorrow morning, reply to this message and we will send a technician at no extra cost."
)

PAGE = """BrightNet Home Internet: Customer Guide

Getting started
Your welcome box contains a router, a power adapter and a network cable. Connect the cable from the wall socket to the port marked WAN, then plug in the power adapter. The light on the front turns orange while the router starts and white when it is online. The first start can take up to ten minutes because the router downloads its latest software. Please do not switch it off during this time.

Connecting your devices
The network name and password are printed on the label under the router. Choose the network on your phone or laptop and type the password exactly as shown, including capital letters. We recommend that you change the password in the BrightNet app on the first day. Choose something that is easy for your family to remember but hard for a neighbour to guess.

Improving the signal
Place the router in the middle of your home, on a shelf and away from the floor. Thick walls, mirrors, fish tanks and microwave ovens all weaken the signal. If one room is still slow, a mesh extender usually helps more than a faster plan. You can borrow an extender from us for fourteen days before you decide to buy it.

Bills and payments
We send your bill on the first day of each month and take the payment on the tenth. The first bill is often higher than expected because it covers the days since installation as well as the month ahead. You can see every charge in the app under Billing. If you think that a charge is wrong, tell us within sixty days and we will investigate it. We never disconnect a customer while a dispute is open.

Moving home
Tell us at least three weeks before you move. We will check whether your new address is covered, book an engineer and transfer your plan. There is no fee if you stay with the same plan. If we cannot serve the new address, you may leave your contract early without a penalty.

Getting help
Most problems disappear when the router is restarted, so please try that first. If it does not help, open the app and choose Help. The chat is open all day, every day, and phone lines are open from eight in the morning until ten at night. Please have your customer number ready, as it helps us to find your account quickly."""

JSON_TEXT = json.dumps(
    {
        "ticket_id": "BN-20417",
        "customer": {"id": 88213, "name": "Farida Khan", "plan": "Fibre 200"},
        "category": "Technical",
        "priority": "Medium",
        "created_at": "2026-12-21T19:42:10+05:30",
        "tags": ["router", "evening", "disconnects"],
        "devices": [{"type": "router", "firmware": "4.1.7", "online": False}],
    },
    indent=2,
)

# "My internet connection has been dropping every evening since Monday."
TAMIL = "திங்கட்கிழமை முதல் ஒவ்வொரு மாலையும் என் இணைய இணைப்பு துண்டிக்கப்படுகிறது."

TEXTS = {
    "Sentence": SENTENCE,
    "Paragraph": PARAGRAPH,
    "Page": PAGE,
    "JSON": JSON_TEXT,
    "Tamil sentence": TAMIL,
}
