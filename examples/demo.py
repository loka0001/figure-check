"""A made-up market note, three made-up sources, and three planted mistakes."""
from figure_check import check

SOURCES = {
    "survey.txt": "We asked 412 clinics in Riyadh. 268 of them use an online booking system. Average wait time fell from 50 minutes in 2024 to 38 minutes in 2026.",
    "accounts.txt": "Revenue was SAR 48,260,000 in 2025 and SAR 57,912,000 in 2026. Operating costs were SAR 31.4 million in 2026.",
    "ministry_ar.txt": "بلغ عدد العيادات المرخصة ٣٬٤٥٠ عيادة، منها ٢١٪ خارج المدن الرئيسية. وبلغ الإنفاق ١٫٨ مليار ريال.",
}
REPORT = """The clinic market is growing. Revenue reached SAR 57.9 million in 2026, a rise of 20%.
Of 412 clinics surveyed, 65% already use online booking. Average waiting time dropped by 24%.
There are 3,450 licensed clinics, and 21% are outside the main cities.
يصل الإنفاق إلى ١٫٨ مليار ريال، بينما تبلغ حصة العيادات الخاصة ٤٣٪.
Operating costs were SAR 34.1 million, and patient satisfaction stands at 87%."""

if __name__ == "__main__":
    findings = check(REPORT, SOURCES)
    for f in findings:
        print(f"{f.status:<11}{f.figure.text:<14}{f.how or ', '.join(f.sources)}")
    print(f"\n{sum(f.status == 'not found' for f in findings)} of {len(findings)} figures have no source.")
