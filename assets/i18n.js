/*
 * Traducerea site-ului: română (implicit), engleză, germană.
 *
 * Textul românesc stă direct în HTML. Elementele traductibile au:
 *   data-i18n="cheie"                    → conținutul (HTML) e înlocuit cu traducerea
 *   data-i18n-attr="placeholder:cheie"   → atribute (mai multe, separate prin virgulă)
 * Pentru română se refolosește conținutul original din HTML.
 * Textele din JavaScript se iau cu window.I18N.t('cheie').
 */
(function () {
  'use strict';

  const LIMBI = ['ro', 'en', 'de'];

  const DICT = {
    en: {
      "page.thanks.title": "Thank you! – Brațe Prietene Association",
      "page.thanks.desc": "Thank you for your donation.",
      "help.short": "<h2>In short</h2><ul><li><strong>Who can write to us:</strong> a patient with ACC, or a family member with the patient’s consent.</li><li><strong>What to include in your first message:</strong> your name, a phone number, who is writing and a few lines about the situation. No medical documents.</li><li><strong>What happens next:</strong> we contact you for a conversation. You send documents only if needed, through a private link.</li><li><strong>Where to write:</strong> <a href=\"mailto:contact@brateprietene.ro\">contact@brateprietene.ro</a></li></ul>",
      "help.faqTitle": "Frequently asked questions",
      "help.faq": "<details><summary>How long until I get a reply?</summary><p>We cannot promise a deadline: we are a small association with limited resources, and we reply as soon as we can. If you have an urgent medical problem, do not wait for our reply: call your local emergency number (112 in Europe) or see your doctor.</p></details><details><summary>Who sees my information?</summary><p>Only the people in the association who need it to review your request. We publish nothing about your health without your separate written consent.</p></details><details><summary>Why shouldn’t I send documents by email?</summary><p>Ordinary email is not end-to-end encrypted, and medical documents are sensitive data. Through the private link we send you, the files are encrypted, and the link is password-protected and expires.</p></details><details><summary>How long do you keep my data?</summary><p>For as long as it takes to review the request and provide support, then for at most one year. Supporting documents for payments are kept for as long as Romanian accounting law requires. If you withdraw your consent, we delete them earlier. The details are in the <a href=\"confidentialitate\">Privacy policy</a>.</p></details><details><summary>Will my story appear on the website?</summary><p>Only if you want it to, and only after you sign the consent for publishing your story and medical information.</p></details>",
      "bank.copyManual": "Selected: Ctrl+C",
      "copy.cif": "Copy the association’s tax ID",
      "trust.cif": "Tax ID",
      "trust.rest": "Civil ruling no. 4948/CC/2026, Cluj-Napoca Court · Listed in the Romanian register of entities eligible for tax deductions (<a href=\"https://www.anaf.ro\" target=\"_blank\" rel=\"noopener\">check on anaf.ro</a>)",
      "how.asoc": "Card and bank transfer: <strong>into the association’s accounts</strong>, reported publicly under <a href=\"transparenta\" data-i18n-link=\"transparenta\">Transparency</a>.",
      "tr.recon": "Reconciliation",
      "tr.reconUses": "spent + available",
      "page.home.title": "Brațe Prietene Association | Support for cancer patients",
      "page.home.desc": "No one should fight illness alone. The Brațe Prietene Association helps cancer patients, especially people with adenoid cystic carcinoma (ACC), access modern, personalized treatments.",
      "page.acc.title": "What is adenoid cystic carcinoma (ACC) | Brațe Prietene Association",
      "page.acc.desc": "A rare cancer that most often starts in the salivary glands: what it is, its two subtypes and the treatment options available today.",
      "page.help.title": "Ask for support | Brațe Prietene Association",
      "page.help.desc": "How a patient with adenoid cystic carcinoma (ACC), or their family, can ask the Brațe Prietene Association for support.",
      "page.privacy.title": "Privacy policy | Brațe Prietene Association",
      "page.privacy.desc": "What personal data the Brațe Prietene Association processes, why, and what your rights are.",
      "page.terms.title": "Terms and conditions | Brațe Prietene Association",
      "page.terms.desc": "The terms of use of the Brațe Prietene Association website.",
      "page.feedback.title": "Feedback | Brațe Prietene Association",
      "page.feedback.desc": "Send us an opinion, an idea or a mistake you found on the site.",
      'art.searchLabel': 'Search the articles',
      'art.searchPh': 'Search (in Romanian): screening, fibre, HPV…',
      'art.clear': 'Clear search',
      'art.topics': 'Topics',
      'art.allTopics': 'All',
      'art.older': 'Show older articles',
      'art.none': 'No article matches. Try another word or choose “All”.',
      'art.partial': 'No article contains all the terms. Closest results:',
      'art.one': 'article found',
      'art.many': 'articles found',
      'links.page': 'Resources page',
      'art.homeTitle': 'Recent articles',
      'art.all': 'All articles',
      'art.carousel': 'carousel',
      'art.prev': 'Previous article',
      'art.next': 'Next article',
      'art.pause': 'Stop automatic scrolling',
      'art.play': 'Start automatic scrolling',
      'nav.articles': 'Articles',
      'art.title': 'Articles',
      'art.lead': 'Information about cancer that everyone can understand: prevention, screening, treatments and nutrition, with verified sources.',
      'art.onlyRo': 'The articles are available in Romanian only.',
      'art.back': 'All articles',
      'art.more': 'More articles',
      'page.articles.title': 'Articles | Brațe Prietene Association',
      'page.articles.desc': 'Articles about cancer that everyone can understand: prevention, screening, data and nutrition. With verified sources.',
      'r230.easy': '<strong>All you do is fill in and sign the form online.</strong> The association does the rest: we file it with ANAF on your behalf. There is nothing to print, send or submit.',
      'copy.ibanRon': 'Copy the IBAN in lei',
      'copy.ibanEur': 'Copy the IBAN in euros',
      'copy.ibanUsd': 'Copy the IBAN in dollars',
      'copy.swift': 'Copy the SWIFT/BIC code',
      'copy.zelleName': 'Copy the Zelle recipient name',
      'copy.zelleTel': 'Copy the Zelle phone number',
      'copy.mail': 'Copy the email address',
      'trt.caption': 'Amounts raised and used',
      'trt.asoc': 'Received in the association’s accounts',
      'trt.zelle': 'Received directly by Alex through Zelle',
      'trt.zelleNote': 'does not go through the association’s accounts',
      'trt.total': 'Total raised',
      'trt.alexNote': 'includes the amounts received directly through Zelle',
      'trt.disp': 'Available now (association accounts and Stripe)',
      'nav.faq': 'FAQ',
      'page.faq.title': 'FAQ | Brațe Prietene Association',
      'page.faq.desc': 'Answers to frequently asked questions about the Brațe Prietene Association: how to donate, where the money goes, Zelle, redirecting 3.5% of income tax, company sponsorship and support for patients.',
      'zelle.open': 'Zelle (from the US), directly to Alex',
      'how.faq': 'Frequently asked questions about donations →',
      'trs.updated': 'Updated on',
      'nav.home': 'Home',
      'nav.about': 'About us',
      'nav.story': 'Alex’s story',
      'nav.transparency': 'Transparency',
      'nav.contact': 'Contact',
      'nav.menu': 'Menu',
      'nav.label': 'Main menu',
      'how.title': 'How you can help',
      'how.lead': 'Choose the option that suits you. Donations go to the association’s account; the only exception is Zelle, explained below.',
      'how.all': 'All ways to donate and frequently asked questions →',
      'bank.show': 'Show bank details (IBAN)',
      'tax.short': 'You can support the association without donating money out of your own pocket.',
      'tax.more': 'Redirect 3.5%',
      'firms.q': 'Do you represent a company?',
      'firms.text': 'Your company can support the association with a sponsorship contract, including by redirecting up to 20% of its corporate income tax.',
      'firms.btn': 'Sponsorship options',
      'trs.total': 'donations received',
      'trs.spent': 'Spent',
      'trs.avail': 'Available balance',
      'trs.where': 'Right now, donations cover the costs of Alex’s treatment in the US and, in a small part, the association’s running costs. Amounts are net, after fees, since the association was founded (May 2026).',
      'trs.full': 'See the full financial report',
      'about.more': 'More about us',
      'about.help': 'If you or someone you love has been diagnosed with ACC, we can help.',
      'about.projects': 'Our projects',
      'about.data': 'About the association',
      'about.body': '<h2>What we do</h2><ul><li><strong>Treatment options, clinical trials and second opinions.</strong> We share with ACC patients what we have learned along the way and help them find suitable clinical trials and centres where they can get a second opinion. Treatment decisions are made together with their doctor.</li><li><strong>Fundraising campaigns.</strong> When a treatment has costs the patient cannot cover, we can organise a campaign on our website and pages.</li><li><strong>Information in Romanian.</strong> We explain in plain words <a href="acc">what adenoid cystic carcinoma is</a>, how it is treated and which clinical trials exist, and on Facebook and Instagram we write about prevention, treatments and myths, with checked sources.</li></ul><p>You can find out how to ask for support on the <a href="cere-sprijin">Ask for support</a> page.</p><h2>How we work</h2><ul><li>Every amount received and spent appears on the <a href="transparenta">Transparency</a> page.</li><li>For fundraising campaigns, the association’s Board of Directors reviews every request, and the money is paid to the patient on the basis of supporting documents.</li><li>We do not provide medical services or medical advice.</li></ul>',
      'about.datalist': '<li><strong>Name:</strong> Asociația Brațe Prietene</li><li><strong>Tax ID:</strong> 54572354</li><li><strong>Legal personality:</strong> civil ruling no. 4948/CC/2026, Cluj-Napoca Court</li><li><strong>Registered office:</strong> Cluj-Napoca, Romania</li><li><strong>Listed in</strong> the Romanian register of entities eligible for tax deductions (you can check it on <a href="https://www.anaf.ro" target="_blank" rel="noopener">anaf.ro</a> by tax ID)</li><li><strong>Contact:</strong> <a href="mailto:contact@brateprietene.ro">contact@brateprietene.ro</a></li>',
      'foot.legal': 'Tax ID 54572354 · Legal personality: civil ruling no. 4948/CC/2026, Cluj-Napoca Court · Cluj-Napoca, Romania',
      'foot.write': 'Write to us:',
      'foot.h.org': 'The association',
      'foot.h.help': 'How you can help',
      'foot.h.info': 'Information',
      'foot.acc': 'What is ACC',
      'foot.res': 'Useful resources',
      'foot.donate': 'Donate',
      'foot.230': 'Redirect 3.5%',
      'foot.firms': 'Sponsorship for companies',
      'page.about.title': 'About us | Brațe Prietene Association',
      'page.about.desc': 'The Brațe Prietene Association in Cluj-Napoca supports cancer patients, especially people with rare cancers such as adenoid cystic carcinoma (ACC): mission, activities, projects and details about the association.',
      'page.donate.title': 'Donate | Brațe Prietene Association',
      'page.donate.h1': 'Donate',
      'page.donate.desc': 'How to donate to the Brațe Prietene Association: by card (lei, euros, dollars), by bank transfer, through Zelle from the US, or by redirecting 3.5% of your income tax. Plus frequently asked questions.',
      'page.r230.title': 'Redirect 3.5% of your income tax | Brațe Prietene Association',
      'page.r230.desc': 'How to redirect 3.5% of your Romanian income tax to the Brațe Prietene Association for free with Form 230: who can do it, the steps, what you need and the deadline.',
      'page.firms.title': 'Sponsorship for companies | Brațe Prietene Association',
      'page.firms.desc': 'How a company can sponsor the Brațe Prietene Association: a sponsorship contract generated on the spot, a bank transfer or a redirection through Form 177, deducted from corporate income tax.',
      'page.transp.title': 'Transparency | Brațe Prietene Association',
      'page.transp.desc': 'How much the Brațe Prietene Association has raised and where the money went: total donations, sources, spending, available balance and the exchange rates used.',
      'page.res.title': 'Useful resources | Brațe Prietene Association',
      'page.res.desc': 'Useful resources about adenoid cystic carcinoma (ACC): patient organisations, clinical trial registries and information materials.',
      'r230.lead': 'You can support the association without donating money out of your own pocket: part of the income tax you pay anyway comes to us instead of staying with the state budget.',
      'r230.box': 'You fill in Form 230 online in a few steps and sign it on screen. You can tick the 2-year option so you don’t have to fill in the form again next year.',
      'r230.body': '<h2>Who can redirect</h2><ul><li>With <strong>Form 230</strong>: people who had income from salaries, or income treated as salary, in Romania in the previous year.</li><li>If you have other income, for example from self-employment or rent, you can redirect up to 3.5% of the tax through the <strong>Single Tax Return</strong> (form 212).</li></ul><h2>The steps</h2><ol class="steps-simple"><li>Press the <strong>Redirect</strong> button above. The online form opens, through the formular230.ro platform.</li><li>Fill in the details requested: your name, personal numeric code (CNP) and home address.</li><li>Sign on screen and send it. That is all you need to do: the association files the form with ANAF for you.</li></ol><p>You can also file Form 230 yourself, in the ANAF Virtual Private Space (SPV) or at ANAF, with the association’s details: <strong>Asociația Brațe Prietene</strong>, tax ID <strong>54572354</strong>, IBAN <strong>RO03 BTRL RONC RT0D E838 3501</strong> (Banca Transilvania).</p><h2>What you need</h2><p>You don’t need any documents, only your identification details (name, CNP and address).</p><h2>The deadline</h2><p>The form is filed by 25 May, for the previous year’s income. The deadline for the current year is shown next to the button.</p><h2>About the association</h2><p>Asociația Brațe Prietene (tax ID 54572354) is listed in the Romanian register of entities eligible for tax deductions. You can check it on <a href="https://www.anaf.ro" target="_blank" rel="noopener">anaf.ro</a> by searching for the tax ID.</p><p class="fine">The information on this page is general and does not replace a tax adviser.</p>',
      'res.lead': 'Organisations, clinical trial registries and materials about adenoid cystic carcinoma. Our own explanations of the disease are on the <a href="acc">What is ACC</a> page.',
      'co.registry': 'You can check the association’s listing (tax ID 54572354) in the public register on <a href="https://www.anaf.ro" target="_blank" rel="noopener">anaf.ro</a> by searching for the tax ID.',
      'tr.docs': 'On request, we can send the supporting documents (invoices, receipts, bank statements), with confidential details blacked out. Write to us at <a href="mailto:contact@brateprietene.ro">contact@brateprietene.ro</a>.',
      'footer.disclaimer': 'Terms and conditions',
      'footer.feedback': 'Feedback',
      'footer.faq': 'FAQ',
      'faq.title': 'Frequently asked questions',
      'faq.list': '<details><summary>How can I donate?</summary><p>By bank transfer in lei, euros or dollars, by card (through Stripe), or, if you pay income tax in Romania, by redirecting 3.5% of your income tax for free. Companies can support the association with a sponsorship contract. All the options are on the <a href="./#sustine">home page</a>.</p></details><details><summary>Can I donate from abroad?</summary><p>Yes. The association has accounts in lei, euros and dollars at Banca Transilvania (SWIFT/BIC: BTRLRO22). By card you can donate in lei, euros or dollars from any country. If you have an account with a US bank, you can also send money through Zelle, but then it goes directly to Alex, not to the association.</p></details><details><summary>What is the difference between Zelle and a donation to the association?</summary><p>With Zelle, the money goes directly to Alex’s personal account in the US, and the association does not issue a receipt for it. By bank transfer or card, the money goes to the association’s account. We also include the amounts received through Zelle in our public report.</p></details><details><summary>What is the money spent on?</summary><p>Right now, donations cover the costs of Alex’s treatment in the US: the medical costs, but also travel, accommodation and living costs during the treatment. A small part may cover the association’s running costs, such as bank fees and the website. Details in <a href="transparenta#cum-folosim">How we use the money</a>.</p></details><details><summary>What happens if more money is raised than needed?</summary><p>The remaining amounts go to Alex’s next treatment or to the association’s other cancer projects. The same applies if the treatment is interrupted, if the clinical trial ends or if Alex no longer needs the money. We will announce any change in how the money is used on the website.</p></details><details><summary>How can I check where the money went?</summary><p>On the <a href="transparenta">Transparency</a> page we publish the total raised, where it came from and where it went, based on the association’s bank statements, the Stripe report and the amounts received through Zelle. On request, we send the supporting documents (invoices, receipts, bank statements), with confidential details blacked out.</p></details><details><summary>Is the association officially registered?</summary><p>Yes. Asociația Brațe Prietene has the tax ID 54572354 and legal personality under civil ruling no. 4948/CC/2026 of the Cluj-Napoca Court. It is listed in the Romanian register of entities eligible for tax deductions. You can check it on <a href="https://www.anaf.ro" target="_blank" rel="noopener">anaf.ro</a> by searching for the tax ID.</p></details><details><summary>How do I redirect 3.5% of my income tax? Does it cost me anything?</summary><p>It costs you nothing: part of the tax you pay anyway goes to the association instead of staying with the state. If you are an employee in Romania, you fill in Form 230 online on the <a href="redirectioneaza-3-5">Redirect 3.5%</a> page, where the deadline is also shown. You can tick the 2-year option so you don’t have to fill in the form again next year.</p></details><details><summary>Can I deduct my donation from my taxes?</summary><p>Not as a private individual in Romania. You can, however, redirect 3.5% of your income tax for free with Form 230. Companies can deduct sponsorship from their corporate income tax: up to 20% of the tax, within 0.75% of turnover.</p></details><details><summary>I represent a company. How can we sponsor you?</summary><p>With a sponsorship contract, in one of two ways: a direct bank transfer at any time during the year, deducted from the tax through the annual return (form 101), or a redirection through Form 177, with no payment from the company’s account, after the end of the fiscal year. On the <a href="sponsorizare-firme">Sponsorship for companies</a> page, the contract for a transfer is generated right on the website.</p></details><details><summary>Will my name be published if I donate?</summary><p>No. Donors’ names are not published. If you donate by card, only Stripe sees your full card details, not the association. You can read how we use your data in the <a href="confidentialitate" data-i18n-link="confidentialitate">Privacy policy</a>.</p></details><details><summary>I, or someone I love, have adenoid cystic carcinoma (ACC). How can you help?</summary><p>We can help you find treatment options, clinical trials or a second opinion, and we can organise a fundraising campaign. Fill in the form on the <a href="cere-sprijin" data-i18n-link="cere-sprijin">Ask for support</a> page. You can read about the disease on the <a href="acc" data-i18n-link="acc">What is ACC</a> page.</p></details><details><summary>Do you give medical advice?</summary><p>No. The association does not provide medical services. The information on the website and in our posts is for information only and does not replace consultation, diagnosis or treatment by a doctor. Every treatment decision is made together with your doctor.</p></details><details><summary>How can I help without donating?</summary><p>Redirect 3.5% of your income tax, share our <a href="https://www.facebook.com/brateprietene" target="_blank" rel="noopener">Facebook</a> and <a href="https://www.instagram.com/brateprietene/" target="_blank" rel="noopener">Instagram</a> pages with a friend, and tell the company you work for about sponsorship. For a rare cancer, every share counts.</p></details><details><summary>How can I contact you?</summary><p>By email at <a href="mailto:contact@brateprietene.ro">contact@brateprietene.ro</a>. For a problem with the website or an idea, use the <a href="feedback" data-i18n-link="feedback">Feedback</a> page.</p></details>',
      'footer.help': 'Ask for support',
      'helpcta.title': 'Do you need support?',
      'helpcta.text': 'If you or someone you love has been diagnosed with adenoid cystic carcinoma (ACC), we can help you find treatment options, clinical trials or a second opinion, and we can organise a fundraising campaign.',
      'helpcta.button': 'Ask for support',
      'help.title': 'Ask for support',
      'help.lead': 'Have you been diagnosed with adenoid cystic carcinoma (ACC), or is someone you love going through it? We have been there too. Here is how we can help.',
      'help.body': '<h2>Who we support</h2><p>We support patients diagnosed with <a href="acc">adenoid cystic carcinoma (ACC)</a>, a rare cancer that most often starts in the salivary glands. The request can be sent by the patient or by a family member, with the patient’s consent.</p><h2>How we can help</h2><ul><li><strong>Treatment options, clinical trials and a second opinion.</strong> We share what we have learned along the way and help you find suitable clinical trials and centres where you can ask for a second opinion. We do not give medical advice: you make treatment decisions together with your doctor.</li><li><strong>Fundraising campaigns.</strong> If your treatment has costs you cannot cover, we can run a campaign on our website and social media pages.</li></ul><h2>The steps</h2><ol><li><strong>Write to us</strong> at <a href="mailto:contact@brateprietene.ro">contact@brateprietene.ro</a>: your name, a phone number, who is writing (the patient or a family member) and a few lines about the situation. Please do not send medical documents at this stage.</li><li><strong>We talk.</strong> We contact you to understand what you need.</li><li><strong>Documents.</strong> If needed, we ask for your medical documents: the diagnosis, medical letters, recent scans and, for a campaign, the treatment plan and the clinic’s price quote. Please do not send them by email, WhatsApp or social media: we will send you a private, password-protected link, valid for a limited time, where you can upload them encrypted.</li><li><strong>The decision.</strong> For fundraising campaigns, the association’s Board reviews the request and decides whether we can support it.</li><li><strong>Written agreement.</strong> Before a campaign we sign a support contract and, separately, your consent to publish your story and medical information.</li><li><strong>The campaign and the money.</strong> The money raised is transferred to the patient on the basis of supporting documents: invoices, receipts, price quotes. All amounts received and spent are published under <a href="transparenta">Transparency</a>.</li></ol><h2>What we cannot promise</h2><ul><li>We cannot guarantee that a request will be approved or that a campaign will raise a given amount.</li><li>We do not provide medical services or medical advice.</li><li>We are a small association with limited resources, so it may take us some time to reply.</li></ul><h2>Your data</h2><p>We use information about your health only to review your request and support you, with your consent. The details are in the <a href="confidentialitate">Privacy policy</a>.</p>',
      'disclaimer.note': 'These terms are available in Romanian. In short: donations are voluntary; the sponsorship contract generator works only in your browser and sends us nothing; the medical information on this site is not medical advice and the tax information is not tax advice; we are not responsible for external websites. Questions: contact@brateprietene.ro.',
      'fb.title': 'Feedback',
      'fb.lead': 'Every opinion helps: something that doesn’t work on the site, missing information, a mistake you found or an idea. Your message goes straight to the association’s email.',
      'fb.sent': 'Thank you! Your message has been sent.',
      'fb.name': 'Name (optional)',
      'fb.email': 'Email (optional, if you would like a reply)',
      'fb.message': 'Message',
      'fb.send': 'Send',
      'fb.privacy': 'Your message is sent to the association through the FormSubmit service. Details in the <a href="confidentialitate">privacy policy</a>.',
      'co.choose': 'Choose how you would like to sponsor',
      'co.optA': 'Direct bank transfer',
      'co.optAdesc': 'The company transfers the amount to the association’s account, at any time during the year. The amount is deducted from corporate income tax through the annual return (form 101).',
      'co.optB': 'Redirection through Form 177',
      'co.optBdesc': 'No payment from the company’s account: after the end of the fiscal year, ANAF transfers part of the corporate income tax owed to the association.',
      'co.oneOption': 'For the same amount, choose only one option.',
      'co.b1': 'Ask us for the redirection contract',
      'co.b1text': 'Write to us and we will send you the contract, which states that payment is made through Form 177. The contract is signed in the year after the one whose tax is redirected: for example, for the 2026 tax, in 2027.',
      'co.b2': 'File Form 177 in SPV',
      'co.b2text': 'Once the contract is signed by both parties, file Form 177 in SPV (the ANAF online portal) by the deadline of the annual corporate income tax return (usually June 25).',
      'co.b3badge': 'ANAF’s step',
      'co.b3': 'ANAF transfers the amount to the association',
      'co.b3text': 'ANAF transfers the amount to the association’s account if the company’s corporate income tax has been paid. This option is not available to companies that owe the minimum turnover tax.',
      'tr.rates': 'National Bank of Romania exchange rates of',
      'tr.s.zelle': 'Zelle (directly to Alex’s account)',
      'footer.privacy': 'Privacy policy',
      'privacy.note': 'This privacy policy is available in Romanian. For questions in English, write to contact@brateprietene.ro.',
      'tr.title': 'What we have raised and where the money went',
      'tr.sub': 'Since the association was founded (May 2026), net amounts after fees.',
      'tr.usesTitle': 'Where the money went',
      'tr.note': 'Source: the association’s bank statements, the Stripe report and the amounts Alex received through Zelle in the US. Amounts are converted to US dollars at the National Bank of Romania rate. To be prudent, “Available now” is calculated as the total raised minus the amount used; the actual account balances may differ slightly (interest, fees, exchange rates). Donors’ names are not published.',
      'tr.updated': 'Transparency · updated',
      'tr.lei': 'lei',
      'tr.s.firme': 'Companies and organizations',
      'tr.s.persoane': 'Bank transfers',
      'tr.s.impozit': '3.5% of income tax',
      'tr.s.card': 'Card (Stripe)',
      'tr.u.alex': 'For Alex’s treatment',
      'tr.u.alti_pacienti': 'For other patients',
      'tr.u.disponibil': 'Available now',
      'tr.u.administrativ': 'Running the association',
      'tr.howTitle': 'How we use the money',
      'tr.how': '<li>Right now, donations cover the costs of Alex’s treatment in the US: the medical costs, but also travel, accommodation and living costs during the treatment.</li><li>A small part may cover the association’s running costs, such as bank fees and the website.</li><li>If more is raised than the treatment costs, if the treatment is interrupted, if the clinical trial ends or if Alex no longer needs the money, the remaining amounts go to Alex’s next treatment or to the association’s other cancer projects.</li><li>We will announce any change in how the money is used here, on the website.</li>',
      'co.copyMail': 'Copy address',
      'tax.whenClosed': 'For tax on {an} income, the form can be submitted from January until May 25, {urm}.',
      'tax.whenOpen': 'Deadline: May 25, {an}, for tax on {prec} income.',
      'zelle.title': 'Zelle (from the US), directly to Alex',
      'zelle.text': 'If you have an account with a US bank, you can send dollars with Zelle, straight from your banking app, with no fees.',
      'zelle.warn': '<strong>Please note: Zelle is not a donation to the association.</strong> The money goes straight to Alex’s personal US account, in dollars, and the association does not issue a receipt for it. If you want your donation to go to the association, please donate by card or bank transfer. We include Zelle amounts in our public reporting too.',
      'zelle.show': 'I understand, show the Zelle details',
      'zelle.label': 'Phone:',
      'zelle.recipient': 'Recipient:',
      'nav.support': 'Support',
      'nav.donate': 'Donate',
      'js.toc': 'On this page',
      'js.donate': 'Donate',
      'js.share': 'Share the story',
      'js.copied': 'Link copied',
      'js.boxTitle': 'You can help',
      'js.boxText': 'By bank transfer (no fees) or by card, in lei, euros or dollars. Every amount matters, and so does every share.',
      'bank.title': 'Bank transfer',
      'bank.text': 'You can donate directly to the association’s account from any bank, in Romania or abroad. Choose the account in the currency you are sending.',
      'bank.ron': 'Romanian lei (RON)',
      'bank.eur': 'Euro (EUR)',
      'bank.usd': 'US dollars (USD)',
      'bank.holder': 'Account holder',
      'bank.bank': 'Bank',
      'bank.ref': 'Payment reference',
      'bank.refValue': 'Donation',
      'bank.copy': 'Copy',
      'bank.copied': 'Copied',
      'thanks.title': 'Thank you for your donation!',
      'thanks.text': 'Your payment has been received and goes to the Brațe Prietene Association’s account. Every contribution helps us keep the treatment going.',
      'thanks.receipt': 'Stripe will email you a receipt for the payment. If you can’t find it within a few minutes, please also check your <strong>Spam</strong> or <strong>Promotions</strong> folder.',
      'thanks.home': 'Back to the website',
      'thanks.story': 'Read Alex’s story',
      'thanks.share': 'You can also help by sharing Alex’s story with friends and family.',
      'meta.title': 'Brațe Prietene Association',
      'meta.description': 'No one should fight illness alone. The Brațe Prietene Association helps cancer patients, especially people with adenoid cystic carcinoma (ACC), access modern, personalized treatments.',
      'lang.label': 'Language',

      'hero.title': 'No one should fight illness <em>alone</em>.',
      'hero.text': 'We support cancer patients, especially people diagnosed with rare cancers such as adenoid cystic carcinoma (ACC), so they have access to information, modern treatments and support throughout their illness.',
      'hero.support': 'Support us',
      'hero.contact': 'Contact us',

      'projects.title': 'Other projects of the association',

      'support.title': 'Support us',
      'support.lead': 'Donations go directly to the association’s account. Right now, they go to Alex’s treatment and, in a small part, to running the association. <a href="transparenta#cum-folosim">How we use the money</a>',
      'card.title': 'Donate by card',
      'card.text': 'Choose the currency and the amount, and donate securely through Stripe, directly to the association’s account.',
      'card.in': 'Donate in:',
      'card.ron': 'Lei',
      'card.eur': 'Euro',
      'card.usd': 'Dollars',
      'tax.title': 'Redirect 3.5% of your income tax',
      'tax.text': 'For employees in Romania: you can redirect 3.5% of your income tax to the association at no cost by filling in Form 230 online. You can tick the 2-year option so you don’t need to fill it in again next year. The form is in Romanian.',
      'tax.button': 'Redirect',
      'firms.cta': '<strong>Do you represent a company?</strong> Companies registered in Romania can support the association through a sponsorship contract, including by redirecting up to 20% of their corporate income tax.',
      'firms.show': 'Sponsorship for companies',
      'firms.hide': 'Hide company sponsorship',

      'co.title': 'Sponsorship for companies',
      'co.lead': 'Companies can support the association through a sponsorship contract. If the company pays corporate income tax in Romania, the sponsorship is deducted from that tax: up to 20% of the corporate income tax, capped at 0.75% of turnover. The association is listed in the Romanian register of entities eligible for tax deductions (Registrul entităților).',
      'co.s1': 'Fill in the company details and download the contract',
      'f.firma': 'Company name',
      'f.sediu': 'Registered office',
      'f.sediu.ph': 'Street, number, town, county',
      'f.regcom': 'Trade Register no.',
      'f.cui': 'CUI (tax ID)',
      'f.iban': 'IBAN',
      'f.banca': 'Bank',
      'f.reprezentant': 'Legal representative',
      'f.reprezentant.ph': 'Full name',
      'f.calitate': 'Position',
      'f.suma': 'Amount (lei)',
      'f.data_plata': 'Payment by <span class="opt">(optional)</span>',
      'f.contact': 'Contact person',
      'f.email': 'Email (the signed contract will be sent here)',
      'f.telefon': 'Phone <span class="opt">(optional)</span>',
      'co.gen': 'Download the contract for signing (PDF)',
      'co.genHint': 'The contract is generated instantly from the details above. It is in Romanian, under Romanian law. Sign it electronically, or print, sign and scan it as a PDF.',
      'co.s2': 'Send the signed contract',
      'co.s2text': 'The button opens your email app with the recipient, subject and company details already filled in. Attach the signed contract and send the email.',
      'co.send': 'Send the contract for signing',
      'co.s2fine': 'If no email app opens, send the signed contract to <a href="mailto:contact@brateprietene.ro">contact@brateprietene.ro</a>.',
      'co.s3badge': 'The association’s step',
      'co.s3': 'Receive the contract signed by the association',
      'co.s3text': 'The association signs the contract and sends it back to the email address in the form.',
      'co.s3warn': 'Transfer the amount only after you receive the contract signed by both parties.',
      'co.s4': 'Transfer the amount',
      'co.s4text': 'Transfer the amount to the account in the contract: IBAN RO03 BTRL RONC RT0D E838 3501, Banca Transilvania. The amount is deducted from corporate income tax, within the legal limits, through the annual corporate income tax return (form 101).',
      'co.s4tax': '<strong>Another option, with no payment from the company’s account:</strong> after the end of the fiscal year, the company can redirect the amount from the corporate income tax it owes by filing Form 177 in SPV (the ANAF online portal) by the deadline of the annual return (usually June 25). In this case ANAF transfers the money, not the company; the contract is signed in the year after the one whose tax is redirected and must state that payment is made through Form 177: write to us and we will send you the right contract. This option is not available to companies that owe the minimum turnover tax. For the same amount, choose only one option.',
      'co.privacy': 'The details you enter stay on your device: the contract is generated in your browser, and you send the email yourself.',

      'sponsors.title': 'Standing with us',
      'links.title': 'Useful resources',
      'sponsors.lead': 'Organizations and companies that support the association through sponsorship contracts. Thank you!',
      'contact.title': 'Contact',
      'contact.phone': 'Phone',
      'footer.org': '<strong>Brațe Prietene Association</strong> · Tax ID (CIF) 54572354 · Legal personality: Civil Decision no. 4948/CC/2026, Cluj-Napoca District Court · Cluj-Napoca, Romania',

      'js.readStory': 'Read the story →',
      'js.loading': 'Loading…',
      'js.ongoing': 'ongoing',
      'js.now': 'I am here now',
      'js.details': 'Details',
      'js.gallery': 'Gallery',
      'js.ctaText': 'You can support this project with a donation to the association’s account.',
      'js.ctaButton': 'Support this project',
      'js.notFound': 'Project not found. <a href="./">Back to the home page</a>',
      'js.loadError': 'The content could not be loaded. Please reload the page.',
      'js.untranslated': 'This page has not been translated into English yet, so it is shown in Romanian.',
      'tip.Istoric medical': 'Medical history',
      'tip.Sport': 'Sport',
      'tip.Familie': 'Family',
      'tip.Tratament': 'Treatment',
      'tip.Consult': 'Consultation',
      'tip.Studiu clinic': 'Clinical trial',
      'tip.Investigație': 'Tests & scans',
      'tip.Etapă importantă': 'Milestone',
      'tip.Ce urmează': 'What comes next',
      'js.generating': 'Generating the contract…',
      'js.generated': 'The contract has been downloaded. Once you have signed it, continue with step 2.',
      'js.genError': 'The contract could not be generated. Reload the page and try again, or write to us at ',
      'js.mailOpened': 'Your email app has opened. Remember to attach the signed contract before sending.'
    },

    de: {
      "page.thanks.title": "Vielen Dank! – Verein Brațe Prietene",
      "page.thanks.desc": "Vielen Dank für Ihre Spende.",
      "help.short": "<h2>Kurz gesagt</h2><ul><li><strong>Wer uns schreiben kann:</strong> Betroffene mit ACC oder ein Familienmitglied mit ihrer Zustimmung.</li><li><strong>Was in die erste Nachricht gehört:</strong> Ihr Name, eine Telefonnummer, wer schreibt und ein paar Zeilen zur Situation. Keine medizinischen Unterlagen.</li><li><strong>Wie es weitergeht:</strong> Wir melden uns für ein Gespräch. Unterlagen senden Sie nur bei Bedarf, über einen privaten Link.</li><li><strong>Wohin Sie schreiben:</strong> <a href=\"mailto:contact@brateprietene.ro\">contact@brateprietene.ro</a></li></ul>",
      "help.faqTitle": "Häufige Fragen",
      "help.faq": "<details><summary>Wie lange dauert es bis zu einer Antwort?</summary><p>Eine Frist können wir nicht versprechen: Wir sind ein kleiner Verein mit begrenzten Mitteln und antworten so schnell wir können. Bei einem dringenden medizinischen Problem warten Sie bitte nicht auf unsere Antwort: Rufen Sie den Notruf 112 an oder wenden Sie sich an Ihre Ärztin oder Ihren Arzt.</p></details><details><summary>Wer sieht meine Informationen?</summary><p>Nur die Personen im Verein, die sie zur Prüfung Ihrer Anfrage brauchen. Über Ihre Gesundheit veröffentlichen wir nichts ohne Ihre gesonderte schriftliche Einwilligung.</p></details><details><summary>Warum keine Unterlagen per E-Mail?</summary><p>Gewöhnliche E-Mails sind nicht Ende-zu-Ende-verschlüsselt, und medizinische Unterlagen sind sensible Daten. Über den privaten Link, den wir Ihnen schicken, werden die Dateien verschlüsselt; der Link ist passwortgeschützt und läuft ab.</p></details><details><summary>Wie lange bewahren Sie meine Daten auf?</summary><p>So lange, wie die Prüfung der Anfrage und die Unterstützung dauern, danach höchstens ein Jahr. Belege für Zahlungen bewahren wir so lange auf, wie es das rumänische Buchhaltungsgesetz verlangt. Wenn Sie Ihre Einwilligung widerrufen, löschen wir sie früher. Einzelheiten finden Sie in der <a href=\"confidentialitate\">Datenschutzerklärung</a>.</p></details><details><summary>Erscheint meine Geschichte auf der Website?</summary><p>Nur wenn Sie es möchten, und erst nachdem Sie die Einwilligung zur Veröffentlichung Ihrer Geschichte und Ihrer medizinischen Informationen unterschrieben haben.</p></details>",
      "bank.copyManual": "Markiert: Strg+C",
      "copy.cif": "Steuernummer des Vereins kopieren",
      "trust.cif": "Steuernummer",
      "trust.rest": "Beschluss Nr. 4948/CC/2026, Amtsgericht Cluj-Napoca · Eingetragen im rumänischen Register der Organisationen, für die Steuerabzüge gewährt werden (<a href=\"https://www.anaf.ro\" target=\"_blank\" rel=\"noopener\">Prüfung auf anaf.ro</a>)",
      "how.asoc": "Karte und Überweisung: <strong>auf die Konten des Vereins</strong>, öffentlich ausgewiesen unter <a href=\"transparenta\" data-i18n-link=\"transparenta\">Transparenz</a>.",
      "tr.recon": "Abstimmung",
      "tr.reconUses": "ausgegeben + verfügbar",
      "page.home.title": "Verein Brațe Prietene | Unterstützung für Krebspatienten",
      "page.home.desc": "Den Kampf gegen die Krankheit führt niemand allein. Der Verein Brațe Prietene unterstützt Krebspatienten, insbesondere Menschen mit adenoid-zystischem Karzinom (ACC), beim Zugang zu modernen, personalisierten Therapien.",
      "page.acc.title": "Was ist das adenoid-zystische Karzinom (ACC) | Verein Brațe Prietene",
      "page.acc.desc": "Ein seltener Krebs, der meist in den Speicheldrüsen entsteht: was er ist, seine zwei Subtypen und die heute verfügbaren Behandlungsmöglichkeiten.",
      "page.help.title": "Unterstützung anfragen | Verein Brațe Prietene",
      "page.help.desc": "Wie Patienten mit adenoid-zystischem Karzinom (ACC) oder ihre Familien den Verein Brațe Prietene um Unterstützung bitten können.",
      "page.privacy.title": "Datenschutzerklärung | Verein Brațe Prietene",
      "page.privacy.desc": "Welche personenbezogenen Daten der Verein Brațe Prietene verarbeitet, wozu und welche Rechte Sie haben.",
      "page.terms.title": "Nutzungsbedingungen | Verein Brațe Prietene",
      "page.terms.desc": "Die Nutzungsbedingungen der Website des Vereins Brațe Prietene.",
      "page.feedback.title": "Feedback | Verein Brațe Prietene",
      "page.feedback.desc": "Schicken Sie uns eine Meinung, eine Idee oder einen Fehler, den Sie auf der Website gefunden haben.",
      'art.searchLabel': 'Artikel durchsuchen',
      'art.searchPh': 'Suche (auf Rumänisch): screening, fibre, HPV…',
      'art.clear': 'Suche löschen',
      'art.topics': 'Themen',
      'art.allTopics': 'Alle',
      'art.older': 'Ältere Artikel anzeigen',
      'art.none': 'Kein Artikel passt. Versuchen Sie ein anderes Wort oder wählen Sie „Alle“.',
      'art.partial': 'Kein Artikel enthält alle Begriffe. Nächstliegende Ergebnisse:',
      'art.one': 'Artikel gefunden',
      'art.many': 'Artikel gefunden',
      'links.page': 'Seite mit Ressourcen',
      'art.homeTitle': 'Neueste Artikel',
      'art.all': 'Alle Artikel',
      'art.carousel': 'Karussell',
      'art.prev': 'Vorheriger Artikel',
      'art.next': 'Nächster Artikel',
      'art.pause': 'Automatisches Blättern anhalten',
      'art.play': 'Automatisches Blättern starten',
      'nav.articles': 'Artikel',
      'art.title': 'Artikel',
      'art.lead': 'Verständliche Informationen über Krebs: Vorbeugung, Früherkennung, Behandlungen und Ernährung, mit geprüften Quellen.',
      'art.onlyRo': 'Die Artikel sind nur auf Rumänisch verfügbar.',
      'art.back': 'Alle Artikel',
      'art.more': 'Weitere Artikel',
      'page.articles.title': 'Artikel | Verein Brațe Prietene',
      'page.articles.desc': 'Verständliche Artikel über Krebs: Vorbeugung, Früherkennung, Daten und Ernährung. Mit geprüften Quellen.',
      'r230.easy': '<strong>Sie füllen das Formular nur online aus und unterschreiben es.</strong> Den Rest erledigt der Verein: Wir reichen es in Ihrem Namen bei der Steuerbehörde ANAF ein. Sie müssen nichts ausdrucken, verschicken oder einreichen.',
      'copy.ibanRon': 'IBAN in Lei kopieren',
      'copy.ibanEur': 'IBAN in Euro kopieren',
      'copy.ibanUsd': 'IBAN in Dollar kopieren',
      'copy.swift': 'SWIFT/BIC-Code kopieren',
      'copy.zelleName': 'Name des Zelle-Empfängers kopieren',
      'copy.zelleTel': 'Zelle-Telefonnummer kopieren',
      'copy.mail': 'E-Mail-Adresse kopieren',
      'trt.caption': 'Gesammelte und verwendete Beträge',
      'trt.asoc': 'Auf den Konten des Vereins eingegangen',
      'trt.zelle': 'Direkt von Alex über Zelle erhalten',
      'trt.zelleNote': 'läuft nicht über die Konten des Vereins',
      'trt.total': 'Insgesamt gesammelt',
      'trt.alexNote': 'einschließlich der direkt über Zelle erhaltenen Beträge',
      'trt.disp': 'Derzeit verfügbar (Vereinskonten und Stripe)',
      'nav.faq': 'FAQ',
      'page.faq.title': 'FAQ | Verein Brațe Prietene',
      'page.faq.desc': 'Antworten auf häufige Fragen zum Verein Brațe Prietene: wie man spendet, wohin das Geld geht, Zelle, Zuweisung von 3,5 % der Einkommensteuer, Unternehmenssponsoring und Unterstützung für Patienten.',
      'zelle.open': 'Zelle (aus den USA), direkt an Alex',
      'how.faq': 'Häufige Fragen zu Spenden →',
      'trs.updated': 'Aktualisiert am',
      'nav.home': 'Startseite',
      'nav.about': 'Über uns',
      'nav.story': 'Alex’ Geschichte',
      'nav.transparency': 'Transparenz',
      'nav.contact': 'Kontakt',
      'nav.menu': 'Menü',
      'nav.label': 'Hauptmenü',
      'how.title': 'So können Sie helfen',
      'how.lead': 'Wählen Sie die Möglichkeit, die zu Ihnen passt. Spenden gehen auf das Konto des Vereins; die einzige Ausnahme ist Zelle, unten erklärt.',
      'how.all': 'Alle Spendenmöglichkeiten und häufige Fragen →',
      'bank.show': 'Bankverbindung anzeigen (IBAN)',
      'tax.short': 'Sie können den Verein unterstützen, ohne Geld aus eigener Tasche zu spenden.',
      'tax.more': '3,5 % zuweisen',
      'firms.q': 'Vertreten Sie ein Unternehmen?',
      'firms.text': 'Ihr Unternehmen kann den Verein mit einem Sponsoringvertrag unterstützen, auch indem es bis zu 20 % seiner Körperschaftsteuer umleitet.',
      'firms.btn': 'Sponsoring-Möglichkeiten',
      'trs.total': 'erhaltene Spenden',
      'trs.spent': 'Ausgaben',
      'trs.avail': 'Verfügbarer Saldo',
      'trs.where': 'Derzeit decken die Spenden die Kosten von Alex’ Behandlung in den USA und zu einem kleinen Teil die laufenden Kosten des Vereins. Die Beträge sind netto, nach Gebühren, seit der Gründung (Mai 2026).',
      'trs.full': 'Vollständigen Finanzbericht ansehen',
      'about.more': 'Mehr über uns',
      'about.help': 'Wenn bei Ihnen oder einem geliebten Menschen ACC diagnostiziert wurde, können wir helfen.',
      'about.projects': 'Unsere Projekte',
      'about.data': 'Angaben zum Verein',
      'about.body': '<h2>Was wir tun</h2><ul><li><strong>Behandlungsmöglichkeiten, klinische Studien und Zweitmeinung.</strong> Wir geben ACC-Patienten weiter, was wir auf unserem Weg gelernt haben, und helfen ihnen, passende klinische Studien und Zentren für eine Zweitmeinung zu finden. Behandlungsentscheidungen treffen sie gemeinsam mit ihrem Arzt.</li><li><strong>Spendenkampagnen.</strong> Wenn eine Behandlung Kosten verursacht, die der Patient nicht tragen kann, können wir eine Kampagne auf unserer Website und unseren Seiten organisieren.</li><li><strong>Informationen auf Rumänisch.</strong> Wir erklären verständlich, <a href="acc">was das adenoidzystische Karzinom ist</a>, wie es behandelt wird und welche klinischen Studien es gibt, und schreiben auf Facebook und Instagram über Vorsorge, Behandlungen und Mythen, mit geprüften Quellen.</li></ul><p>Wie man Unterstützung anfragt, steht auf der Seite <a href="cere-sprijin">Unterstützung anfragen</a>.</p><h2>Wie wir arbeiten</h2><ul><li>Jeder erhaltene und ausgegebene Betrag erscheint auf der Seite <a href="transparenta">Transparenz</a>.</li><li>Bei Spendenkampagnen prüft der Vorstand des Vereins jede Anfrage, und das Geld wird dem Patienten auf Grundlage von Belegen überwiesen.</li><li>Wir erbringen keine medizinischen Leistungen und geben keinen medizinischen Rat.</li></ul>',
      'about.datalist': '<li><strong>Name:</strong> Asociația Brațe Prietene</li><li><strong>Steuernummer:</strong> 54572354</li><li><strong>Rechtsfähigkeit:</strong> Beschluss Nr. 4948/CC/2026, Amtsgericht Cluj-Napoca</li><li><strong>Sitz:</strong> Cluj-Napoca, Rumänien</li><li><strong>Eingetragen</strong> im rumänischen Register der steuerbegünstigten Organisationen (prüfbar auf <a href="https://www.anaf.ro" target="_blank" rel="noopener">anaf.ro</a> mit der Steuernummer)</li><li><strong>Kontakt:</strong> <a href="mailto:contact@brateprietene.ro">contact@brateprietene.ro</a></li>',
      'foot.legal': 'Steuernummer 54572354 · Rechtsfähigkeit: Beschluss Nr. 4948/CC/2026, Amtsgericht Cluj-Napoca · Cluj-Napoca, Rumänien',
      'foot.write': 'Schreiben Sie uns:',
      'foot.h.org': 'Der Verein',
      'foot.h.help': 'So können Sie helfen',
      'foot.h.info': 'Informationen',
      'foot.acc': 'Was ist ACC',
      'foot.res': 'Nützliche Ressourcen',
      'foot.donate': 'Spenden',
      'foot.230': '3,5 % zuweisen',
      'foot.firms': 'Sponsoring für Unternehmen',
      'page.about.title': 'Über uns | Verein Brațe Prietene',
      'page.about.desc': 'Der Verein Brațe Prietene in Cluj-Napoca unterstützt Krebspatienten, insbesondere Menschen mit seltenen Krebsarten wie dem adenoidzystischen Karzinom (ACC): Mission, Tätigkeiten, Projekte und Angaben zum Verein.',
      'page.donate.title': 'Spenden | Verein Brațe Prietene',
      'page.donate.h1': 'Spenden',
      'page.donate.desc': 'So spenden Sie an den Verein Brațe Prietene: mit Karte (Lei, Euro, Dollar), per Überweisung, über Zelle aus den USA oder durch Zuweisung von 3,5 % der Einkommensteuer. Mit häufigen Fragen.',
      'page.r230.title': '3,5 % der Einkommensteuer zuweisen | Verein Brațe Prietene',
      'page.r230.desc': 'So weisen Sie 3,5 % Ihrer rumänischen Einkommensteuer kostenlos mit dem Formular 230 dem Verein Brațe Prietene zu: wer es kann, die Schritte, was Sie brauchen und die Frist.',
      'page.firms.title': 'Sponsoring für Unternehmen | Verein Brațe Prietene',
      'page.firms.desc': 'So kann ein Unternehmen den Verein Brațe Prietene sponsern: sofort erstellter Sponsoringvertrag, Überweisung oder Umleitung über das Formular 177, abziehbar von der Körperschaftsteuer.',
      'page.transp.title': 'Transparenz | Verein Brațe Prietene',
      'page.transp.desc': 'Wie viel der Verein Brațe Prietene gesammelt hat und wohin das Geld ging: Spenden insgesamt, Quellen, Ausgaben, verfügbarer Saldo und verwendete Wechselkurse.',
      'page.res.title': 'Nützliche Ressourcen | Verein Brațe Prietene',
      'page.res.desc': 'Nützliche Ressourcen zum adenoidzystischen Karzinom (ACC): Patientenorganisationen, Register klinischer Studien und Informationsmaterial.',
      'r230.lead': 'Sie können den Verein unterstützen, ohne Geld aus eigener Tasche zu spenden: Ein Teil der Einkommensteuer, die Sie ohnehin zahlen, geht an uns statt an den Staatshaushalt.',
      'r230.box': 'Sie füllen das Formular 230 in wenigen Schritten online aus und unterschreiben es auf dem Bildschirm. Mit der Option für 2 Jahre müssen Sie es im nächsten Jahr nicht erneut ausfüllen.',
      'r230.body': '<h2>Wer zuweisen kann</h2><ul><li>Mit dem <strong>Formular 230</strong>: Personen, die im Vorjahr in Rumänien Einkünfte aus Gehalt oder gehaltsähnliche Einkünfte hatten.</li><li>Wenn Sie andere Einkünfte haben, zum Beispiel aus selbstständiger Tätigkeit oder Vermietung, können Sie bis zu 3,5 % der Steuer über die <strong>Einheitliche Steuererklärung</strong> (Formular 212) zuweisen.</li></ul><h2>Die Schritte</h2><ol class="steps-simple"><li>Klicken Sie oben auf <strong>Zuweisen</strong>. Das Online-Formular öffnet sich, über die Plattform formular230.ro.</li><li>Füllen Sie die verlangten Angaben aus: Name, persönliche Identifikationsnummer (CNP) und Wohnadresse.</li><li>Unterschreiben Sie auf dem Bildschirm und senden Sie es ab. Mehr müssen Sie nicht tun: Der Verein reicht das Formular für Sie bei der Steuerbehörde ANAF ein.</li></ol><p>Sie können das Formular 230 auch selbst einreichen, im Virtuellen Privatbereich (SPV) der ANAF oder bei der ANAF, mit den Angaben des Vereins: <strong>Asociația Brațe Prietene</strong>, Steuernummer <strong>54572354</strong>, IBAN <strong>RO03 BTRL RONC RT0D E838 3501</strong> (Banca Transilvania).</p><h2>Was Sie brauchen</h2><p>Sie brauchen keine Dokumente, nur Ihre Identifikationsdaten (Name, CNP und Adresse).</p><h2>Die Frist</h2><p>Das Formular wird bis zum 25. Mai für die Einkünfte des Vorjahres eingereicht. Die Frist für das laufende Jahr steht neben der Schaltfläche.</p><h2>Über den Verein</h2><p>Asociația Brațe Prietene (Steuernummer 54572354) ist im rumänischen Register der steuerbegünstigten Organisationen eingetragen. Sie können das auf <a href="https://www.anaf.ro" target="_blank" rel="noopener">anaf.ro</a> mit der Steuernummer prüfen.</p><p class="fine">Die Informationen auf dieser Seite sind allgemein und ersetzen keine Steuerberatung.</p>',
      'res.lead': 'Organisationen, Register klinischer Studien und Materialien zum adenoidzystischen Karzinom. Unsere eigenen Erklärungen zur Krankheit stehen auf der Seite <a href="acc">Was ist ACC</a>.',
      'co.registry': 'Sie können die Eintragung des Vereins (Steuernummer 54572354) im öffentlichen Register auf <a href="https://www.anaf.ro" target="_blank" rel="noopener">anaf.ro</a> über die Steuernummer prüfen.',
      'tr.docs': 'Auf Anfrage senden wir die Belege (Rechnungen, Quittungen, Kontoauszüge), vertrauliche Angaben geschwärzt. Schreiben Sie uns an <a href="mailto:contact@brateprietene.ro">contact@brateprietene.ro</a>.',
      'footer.disclaimer': 'Nutzungsbedingungen',
      'footer.feedback': 'Feedback',
      'footer.faq': 'Häufige Fragen',
      'faq.title': 'Häufige Fragen',
      'faq.list': '<details><summary>Wie kann ich spenden?</summary><p>Per Banküberweisung in Lei, Euro oder Dollar, mit Karte (über Stripe) oder, wenn Sie in Rumänien Einkommensteuer zahlen, indem Sie kostenlos 3,5 % Ihrer Einkommensteuer umleiten. Unternehmen können den Verein mit einem Sponsoringvertrag unterstützen. Alle Möglichkeiten finden Sie auf der <a href="./#sustine">Startseite</a>.</p></details><details><summary>Kann ich aus dem Ausland spenden?</summary><p>Ja. Der Verein hat Konten in Lei, Euro und Dollar bei der Banca Transilvania (SWIFT/BIC: BTRLRO22). Mit Karte können Sie aus jedem Land in Lei, Euro oder Dollar spenden. Wenn Sie ein Konto bei einer US-Bank haben, können Sie auch über Zelle senden, dann geht das Geld aber direkt an Alex, nicht an den Verein.</p></details><details><summary>Was ist der Unterschied zwischen Zelle und einer Spende an den Verein?</summary><p>Über Zelle geht das Geld direkt auf Alex’ Privatkonto in den USA, und der Verein stellt dafür keine Quittung aus. Per Überweisung oder Karte geht das Geld auf das Konto des Vereins. Auch die über Zelle erhaltenen Beträge nehmen wir in unseren öffentlichen Bericht auf.</p></details><details><summary>Wofür wird das Geld ausgegeben?</summary><p>Derzeit decken die Spenden die Kosten von Alex’ Behandlung in den USA: die medizinischen Kosten, aber auch Reise, Unterkunft und Lebenshaltung während der Behandlung. Ein kleiner Teil kann die laufenden Kosten des Vereins decken, zum Beispiel Bankgebühren und die Website. Details unter <a href="transparenta#cum-folosim">Wie wir das Geld verwenden</a>.</p></details><details><summary>Was passiert, wenn mehr Geld gesammelt wird als nötig?</summary><p>Die übrigen Beträge fließen in Alex’ nächste Behandlung oder in andere Krebsprojekte des Vereins. Dasselbe gilt, wenn die Behandlung unterbrochen wird, die klinische Studie endet oder Alex das Geld nicht mehr braucht. Jede Änderung der Verwendung kündigen wir auf der Website an.</p></details><details><summary>Wie kann ich prüfen, wohin das Geld gegangen ist?</summary><p>Auf der Seite <a href="transparenta">Transparenz</a> veröffentlichen wir den Gesamtbetrag, woher er kommt und wohin er ging, auf Grundlage der Kontoauszüge, des Stripe-Berichts und der über Zelle erhaltenen Beträge. Auf Anfrage senden wir die Belege (Rechnungen, Quittungen, Kontoauszüge), mit geschwärzten vertraulichen Angaben.</p></details><details><summary>Ist der Verein offiziell eingetragen?</summary><p>Ja. Asociația Brațe Prietene hat die Steuernummer 54572354 und ist durch den Beschluss Nr. 4948/CC/2026 des Amtsgerichts Cluj-Napoca rechtsfähig. Er ist im rumänischen Register der steuerbegünstigten Organisationen eingetragen. Sie können das auf <a href="https://www.anaf.ro" target="_blank" rel="noopener">anaf.ro</a> mit der Steuernummer prüfen.</p></details><details><summary>Wie leite ich 3,5 % meiner Einkommensteuer um? Kostet mich das etwas?</summary><p>Es kostet Sie nichts: Ein Teil der Steuer, die Sie ohnehin zahlen, geht an den Verein statt an den Staat. Wenn Sie in Rumänien angestellt sind, füllen Sie das Formular 230 online auf der Seite <a href="redirectioneaza-3-5">3,5 % zuweisen</a> aus, wo auch die Frist steht. Sie können die Option für 2 Jahre wählen, damit Sie das Formular im nächsten Jahr nicht erneut ausfüllen müssen.</p></details><details><summary>Kann ich meine Spende von der Steuer absetzen?</summary><p>Als Privatperson in Rumänien nicht. Sie können aber kostenlos 3,5 % Ihrer Einkommensteuer mit dem Formular 230 umleiten. Unternehmen können Sponsoring von der Körperschaftsteuer abziehen: bis zu 20 % der Steuer, höchstens 0,75 % des Umsatzes.</p></details><details><summary>Ich vertrete ein Unternehmen. Wie können wir Sie sponsern?</summary><p>Mit einem Sponsoringvertrag, auf eine von zwei Arten: direkte Überweisung jederzeit im Jahr, die über die jährliche Steuererklärung (Formular 101) von der Steuer abgezogen wird, oder Umleitung über das Formular 177, ohne Zahlung vom Firmenkonto, nach Ende des Geschäftsjahres. Auf der Seite <a href="sponsorizare-firme">Sponsoring für Unternehmen</a> wird der Vertrag für eine Überweisung direkt auf der Website erstellt.</p></details><details><summary>Wird mein Name veröffentlicht, wenn ich spende?</summary><p>Nein. Die Namen der Spender werden nicht veröffentlicht. Wenn Sie mit Karte spenden, sieht nur Stripe Ihre vollständigen Kartendaten, nicht der Verein. Wie wir Ihre Daten verwenden, lesen Sie in der <a href="confidentialitate" data-i18n-link="confidentialitate">Datenschutzerklärung</a>.</p></details><details><summary>Ich oder ein geliebter Mensch habe ein adenoidzystisches Karzinom (ACC). Wie können Sie helfen?</summary><p>Wir können Ihnen helfen, Behandlungsmöglichkeiten, klinische Studien oder eine Zweitmeinung zu finden, und wir können eine Spendenkampagne organisieren. Füllen Sie das Formular auf der Seite <a href="cere-sprijin" data-i18n-link="cere-sprijin">Unterstützung anfragen</a> aus. Erklärungen zur Krankheit finden Sie auf der Seite <a href="acc" data-i18n-link="acc">Was ist ACC</a>.</p></details><details><summary>Geben Sie medizinischen Rat?</summary><p>Nein. Der Verein erbringt keine medizinischen Leistungen. Die Informationen auf der Website und in unseren Beiträgen dienen nur der Information und ersetzen nicht Beratung, Diagnose oder Behandlung durch einen Arzt. Jede Behandlungsentscheidung treffen Sie gemeinsam mit Ihrem Arzt.</p></details><details><summary>Wie kann ich helfen, ohne zu spenden?</summary><p>Leiten Sie 3,5 % Ihrer Einkommensteuer um, teilen Sie unsere Seiten auf <a href="https://www.facebook.com/brateprietene" target="_blank" rel="noopener">Facebook</a> und <a href="https://www.instagram.com/brateprietene/" target="_blank" rel="noopener">Instagram</a> mit Freunden und erzählen Sie Ihrem Arbeitgeber vom Sponsoring. Bei einer seltenen Krebserkrankung zählt jedes Teilen.</p></details><details><summary>Wie kann ich Sie kontaktieren?</summary><p>Per E-Mail an <a href="mailto:contact@brateprietene.ro">contact@brateprietene.ro</a>. Für ein Problem mit der Website oder eine Idee nutzen Sie die Seite <a href="feedback" data-i18n-link="feedback">Feedback</a>.</p></details>',
      'footer.help': 'Unterstützung anfragen',
      'helpcta.title': 'Brauchen Sie Unterstützung?',
      'helpcta.text': 'Wenn bei Ihnen oder einem Ihnen nahestehenden Menschen ein adenoidzystisches Karzinom (ACC) diagnostiziert wurde, helfen wir Ihnen, Behandlungsoptionen, klinische Studien oder eine Zweitmeinung zu finden, und können eine Spendenkampagne organisieren.',
      'helpcta.button': 'Unterstützung anfragen',
      'help.title': 'Unterstützung anfragen',
      'help.lead': 'Wurde bei Ihnen ein adenoidzystisches Karzinom (ACC) diagnostiziert, oder geht ein Ihnen nahestehender Mensch durch diese Erkrankung? Wir kennen das. So können wir helfen.',
      'help.body': '<h2>Wen wir unterstützen</h2><p>Wir unterstützen Patientinnen und Patienten mit <a href="acc">adenoidzystischem Karzinom (ACC)</a>, einer seltenen Krebsart, die meist in den Speicheldrüsen entsteht. Die Anfrage kann die betroffene Person selbst oder ein Familienmitglied mit ihrem Einverständnis stellen.</p><h2>Wie wir helfen können</h2><ul><li><strong>Behandlungsoptionen, klinische Studien und Zweitmeinung.</strong> Wir teilen, was wir auf unserem Weg gelernt haben, und helfen Ihnen, passende klinische Studien und Zentren für eine Zweitmeinung zu finden. Wir geben keine ärztliche Beratung: Entscheidungen über die Behandlung treffen Sie gemeinsam mit Ihrem Arzt.</li><li><strong>Spendenkampagnen.</strong> Wenn Ihre Behandlung Kosten verursacht, die Sie nicht tragen können, können wir eine Kampagne auf unserer Website und unseren Social-Media-Seiten organisieren.</li></ul><h2>Die Schritte</h2><ol><li><strong>Schreiben Sie uns</strong> an <a href="mailto:contact@brateprietene.ro">contact@brateprietene.ro</a>: Ihren Namen, eine Telefonnummer, wer schreibt (die betroffene Person oder ein Familienmitglied) und ein paar Zeilen zur Situation. Bitte senden Sie in diesem Schritt noch keine medizinischen Unterlagen.</li><li><strong>Wir sprechen miteinander.</strong> Wir melden uns, um zu verstehen, was Sie brauchen.</li><li><strong>Unterlagen.</strong> Falls nötig, bitten wir um medizinische Unterlagen: die Diagnose, Arztbriefe, aktuelle Untersuchungen und, für eine Kampagne, den Behandlungsplan und das Preisangebot der Klinik. Bitte senden Sie sie nicht per E-Mail, WhatsApp oder über soziale Netzwerke: Wir schicken Ihnen einen privaten, passwortgeschützten und zeitlich begrenzten Link, über den Sie sie verschlüsselt hochladen können.</li><li><strong>Die Entscheidung.</strong> Über Spendenkampagnen entscheidet der Vorstand des Vereins nach Prüfung der Anfrage.</li><li><strong>Schriftliche Vereinbarung.</strong> Vor einer Kampagne schließen wir einen Unterstützungsvertrag und holen gesondert Ihre Einwilligung zur Veröffentlichung Ihrer Geschichte und Ihrer medizinischen Informationen ein.</li><li><strong>Die Kampagne und das Geld.</strong> Das gesammelte Geld wird auf Grundlage von Belegen an die betroffene Person überwiesen: Rechnungen, Quittungen, Preisangebote. Alle eingegangenen und ausgegebenen Beträge veröffentlichen wir unter <a href="transparenta">Transparenz</a>.</li></ol><h2>Was wir nicht versprechen können</h2><ul><li>Wir können nicht garantieren, dass eine Anfrage angenommen wird oder dass eine Kampagne einen bestimmten Betrag erreicht.</li><li>Wir bieten keine medizinischen Leistungen und keine ärztliche Beratung an.</li><li>Wir sind ein kleiner Verein mit begrenzten Mitteln, daher kann unsere Antwort etwas dauern.</li></ul><h2>Ihre Daten</h2><p>Informationen über Ihre Gesundheit verwenden wir nur, um Ihre Anfrage zu prüfen und Sie zu unterstützen, und nur mit Ihrer Einwilligung. Einzelheiten finden Sie in der <a href="confidentialitate">Datenschutzerklärung</a>.</p>',
      'disclaimer.note': 'Diese Nutzungsbedingungen sind auf Rumänisch verfügbar. Kurz gesagt: Spenden sind freiwillig; der Generator für Sponsoringverträge arbeitet nur in Ihrem Browser und sendet uns keine Daten; die medizinischen Informationen auf dieser Website sind keine ärztliche Beratung und die steuerlichen Informationen keine Steuerberatung; für externe Websites übernehmen wir keine Verantwortung. Fragen: contact@brateprietene.ro.',
      'fb.title': 'Feedback',
      'fb.lead': 'Jede Meinung hilft: etwas, das auf der Website nicht funktioniert, fehlende Informationen, ein gefundener Fehler oder eine Idee. Ihre Nachricht geht direkt an die E-Mail-Adresse des Vereins.',
      'fb.sent': 'Vielen Dank! Ihre Nachricht wurde gesendet.',
      'fb.name': 'Name (optional)',
      'fb.email': 'E-Mail (optional, falls Sie eine Antwort wünschen)',
      'fb.message': 'Nachricht',
      'fb.send': 'Senden',
      'fb.privacy': 'Ihre Nachricht wird über den Dienst FormSubmit an den Verein gesendet. Details in der <a href="confidentialitate">Datenschutzerklärung</a>.',
      'co.choose': 'Wählen Sie, wie Sie sponsern möchten',
      'co.optA': 'Direkte Banküberweisung',
      'co.optAdesc': 'Das Unternehmen überweist den Betrag jederzeit im Laufe des Jahres auf das Konto des Vereins. Der Betrag wird über die jährliche Erklärung (Formular 101) von der Körperschaftsteuer abgezogen.',
      'co.optB': 'Umwidmung über das Formular 177',
      'co.optBdesc': 'Ohne Zahlung vom Firmenkonto: Nach Ende des Geschäftsjahres überweist die ANAF dem Verein einen Teil der geschuldeten Körperschaftsteuer.',
      'co.oneOption': 'Für denselben Betrag gilt nur eine der beiden Möglichkeiten.',
      'co.b1': 'Fordern Sie den Vertrag für die Umwidmung an',
      'co.b1text': 'Schreiben Sie uns, und wir senden Ihnen den Vertrag, der die Zahlung über das Formular 177 vorsieht. Der Vertrag wird im Jahr nach dem Steuerjahr geschlossen, dessen Steuer umgewidmet wird: zum Beispiel für die Steuer 2026 im Jahr 2027.',
      'co.b2': 'Reichen Sie das Formular 177 im SPV ein',
      'co.b2text': 'Sobald der Vertrag von beiden Seiten unterschrieben ist, reichen Sie das Formular 177 im SPV (Online-Portal der ANAF) bis zur Frist der jährlichen Körperschaftsteuererklärung ein (in der Regel 25. Juni).',
      'co.b3badge': 'Schritt der ANAF',
      'co.b3': 'Die ANAF überweist den Betrag an den Verein',
      'co.b3text': 'Die ANAF überweist den Betrag auf das Konto des Vereins, wenn die Körperschaftsteuer des Unternehmens bezahlt ist. Nicht möglich für Unternehmen, die die Mindestumsatzsteuer schulden.',
      'tr.rates': 'Wechselkurse der Rumänischen Nationalbank vom',
      'tr.s.zelle': 'Zelle (direkt auf Alex’ Konto)',
      'footer.privacy': 'Datenschutzerklärung',
      'privacy.note': 'Diese Datenschutzerklärung ist auf Rumänisch verfügbar. Für Fragen auf Deutsch oder Englisch schreiben Sie an contact@brateprietene.ro.',
      'tr.title': 'Was wir gesammelt haben und wohin das Geld ging',
      'tr.sub': 'Seit der Gründung des Vereins (Mai 2026), Nettobeträge nach Gebühren.',
      'tr.usesTitle': 'Wohin das Geld ging',
      'tr.note': 'Quelle: Kontoauszüge des Vereins, Stripe-Bericht und die Beträge, die Alex in den USA über Zelle erhalten hat. Die Beträge sind zum Kurs der Rumänischen Nationalbank in Euro umgerechnet, dazu jeweils der Gegenwert in US-Dollar, der Währung, in der die Behandlung bezahlt wird. Aus Vorsicht wird „Derzeit verfügbar“ als Gesamtbetrag abzüglich der verwendeten Summe berechnet; die tatsächlichen Kontostände können leicht abweichen (Zinsen, Gebühren, Wechselkurse). Namen von Spendern werden nicht veröffentlicht.',
      'tr.updated': 'Transparenz · aktualisiert am',
      'tr.lei': 'Lei',
      'tr.s.firme': 'Unternehmen und Organisationen',
      'tr.s.persoane': 'Banküberweisungen',
      'tr.s.impozit': '3,5 % der Einkommensteuer',
      'tr.s.card': 'Karte (Stripe)',
      'tr.u.alex': 'Für Alex’ Behandlung',
      'tr.u.alti_pacienti': 'Für andere Patienten',
      'tr.u.disponibil': 'Derzeit verfügbar',
      'tr.u.administrativ': 'Arbeit des Vereins',
      'tr.howTitle': 'Wie wir das Geld verwenden',
      'tr.how': '<li>Derzeit decken die Spenden die Kosten von Alex’ Behandlung in den USA: die medizinischen Kosten, aber auch Reise, Unterkunft und Lebenshaltung während der Behandlung.</li><li>Ein kleiner Teil kann die laufenden Kosten des Vereins decken, zum Beispiel Bankgebühren und die Website.</li><li>Wenn mehr gesammelt wird, als die Behandlung kostet, wenn die Behandlung unterbrochen wird, die klinische Studie endet oder Alex das Geld nicht mehr braucht, fließen die verbleibenden Beträge in Alex’ nächste Behandlung oder in andere Krebsprojekte des Vereins.</li><li>Jede Änderung bei der Verwendung des Geldes kündigen wir hier auf der Website an.</li>',
      'co.copyMail': 'Adresse kopieren',
      'tax.whenClosed': 'Für die Steuer auf Einkünfte aus {an} wird das Formular von Januar bis zum 25. Mai {urm} eingereicht.',
      'tax.whenOpen': 'Frist: 25. Mai {an}, für die Steuer auf Einkünfte aus {prec}.',
      'zelle.title': 'Zelle (aus den USA), direkt an Alex',
      'zelle.text': 'Wenn Sie ein Konto bei einer US-Bank haben, können Sie mit Zelle Dollar senden, direkt aus Ihrer Banking-App und ohne Gebühren.',
      'zelle.warn': '<strong>Hinweis: Zelle ist keine Spende an den Verein.</strong> Das Geld geht direkt auf Alex’ privates Konto in den USA, in Dollar, und der Verein stellt dafür keine Quittung aus. Wenn Ihre Spende an den Verein gehen soll, spenden Sie bitte mit Karte oder per Überweisung. Auch die Zelle-Beträge legen wir öffentlich offen.',
      'zelle.show': 'Verstanden, Zelle-Daten anzeigen',
      'zelle.label': 'Telefon:',
      'zelle.recipient': 'Empfänger:',
      'nav.support': 'Unterstützen',
      'nav.donate': 'Spenden',
      'js.toc': 'Auf dieser Seite',
      'js.donate': 'Spenden',
      'js.share': 'Geschichte teilen',
      'js.copied': 'Link kopiert',
      'js.boxTitle': 'Sie können helfen',
      'js.boxText': 'Per Banküberweisung (ohne Gebühren) oder mit Karte, in Lei, Euro oder Dollar. Jeder Betrag zählt, und jedes Teilen auch.',
      'bank.title': 'Banküberweisung',
      'bank.text': 'Sie können direkt auf das Konto des Vereins spenden, von jeder Bank, im In- und Ausland. Wählen Sie das Konto in der Währung Ihrer Überweisung.',
      'bank.ron': 'Rumänische Lei (RON)',
      'bank.eur': 'Euro (EUR)',
      'bank.usd': 'US-Dollar (USD)',
      'bank.holder': 'Kontoinhaber',
      'bank.bank': 'Bank',
      'bank.ref': 'Verwendungszweck',
      'bank.refValue': 'Spende',
      'bank.copy': 'Kopieren',
      'bank.copied': 'Kopiert',
      'thanks.title': 'Vielen Dank für Ihre Spende!',
      'thanks.text': 'Ihre Zahlung ist eingegangen und geht auf das Konto des Vereins Brațe Prietene. Jeder Beitrag hilft uns, die Behandlung fortzusetzen.',
      'thanks.receipt': 'Den Zahlungsbeleg erhalten Sie von Stripe per E-Mail. Falls Sie ihn nach einigen Minuten nicht finden, sehen Sie bitte auch im Ordner <strong>Spam</strong> oder <strong>Werbung</strong> nach.',
      'thanks.home': 'Zurück zur Website',
      'thanks.story': 'Alex’ Geschichte lesen',
      'thanks.share': 'Sie helfen uns auch, wenn Sie Alex’ Geschichte an Freunde und Familie weitergeben.',
      'meta.title': 'Verein Brațe Prietene',
      'meta.description': 'Den Kampf gegen die Krankheit führt niemand allein. Der Verein Brațe Prietene unterstützt Krebspatienten, insbesondere Menschen mit adenoid-zystischem Karzinom (ACC), beim Zugang zu modernen, personalisierten Therapien.',
      'lang.label': 'Sprache',

      'hero.title': 'Den Kampf gegen die Krankheit führt niemand <em>allein</em>.',
      'hero.text': 'Wir unterstützen Krebspatienten, insbesondere Menschen mit seltenen Krebsarten wie dem adenoidzystischen Karzinom (ACC), damit sie Zugang zu Informationen, modernen Behandlungen und Unterstützung während der Krankheit haben.',
      'hero.support': 'Unterstützen Sie uns',
      'hero.contact': 'Kontakt',

      'projects.title': 'Weitere Projekte des Vereins',

      'support.title': 'Unterstützen Sie uns',
      'support.lead': 'Spenden gehen direkt auf das Konto des Vereins. Derzeit fließen sie in Alex’ Behandlung und zu einem kleinen Teil in die Arbeit des Vereins. <a href="transparenta#cum-folosim">Wie wir das Geld verwenden</a>',
      'card.title': 'Mit Karte spenden',
      'card.text': 'Wählen Sie Währung und Betrag und spenden Sie sicher über Stripe, direkt auf das Konto des Vereins.',
      'card.in': 'Spenden in:',
      'card.ron': 'Lei',
      'card.eur': 'Euro',
      'card.usd': 'Dollar',
      'tax.title': '3,5 % der Einkommensteuer zuweisen',
      'tax.text': 'Für Angestellte in Rumänien: Mit dem Formular 230 können Sie dem Verein kostenlos 3,5 % Ihrer Einkommensteuer zuweisen, online. Mit der Option für 2 Jahre müssen Sie das Formular im nächsten Jahr nicht erneut ausfüllen. Das Formular ist auf Rumänisch.',
      'tax.button': 'Zuweisen',
      'firms.cta': '<strong>Vertreten Sie ein Unternehmen?</strong> In Rumänien registrierte Unternehmen können den Verein mit einem Sponsoringvertrag unterstützen und dafür bis zu 20 % ihrer Körperschaftsteuer umwidmen.',
      'firms.show': 'Sponsoring für Unternehmen',
      'firms.hide': 'Unternehmenssponsoring ausblenden',

      'co.title': 'Sponsoring für Unternehmen',
      'co.lead': 'Unternehmen können den Verein mit einem Sponsoringvertrag unterstützen. Zahlt das Unternehmen in Rumänien Körperschaftsteuer, wird das Sponsoring von dieser Steuer abgezogen: bis zu 20 % der Körperschaftsteuer, höchstens 0,75 % des Umsatzes. Der Verein ist im rumänischen Register der steuerbegünstigten Einrichtungen (Registrul entităților) eingetragen.',
      'co.s1': 'Firmendaten eingeben und Vertrag herunterladen',
      'f.firma': 'Firmenname',
      'f.sediu': 'Firmensitz',
      'f.sediu.ph': 'Straße, Hausnummer, Ort, Kreis',
      'f.regcom': 'Handelsregisternummer',
      'f.cui': 'CUI (Steuernummer)',
      'f.iban': 'IBAN',
      'f.banca': 'Bank',
      'f.reprezentant': 'Gesetzlicher Vertreter',
      'f.reprezentant.ph': 'Vor- und Nachname',
      'f.calitate': 'Funktion',
      'f.suma': 'Betrag (Lei)',
      'f.data_plata': 'Zahlung bis <span class="opt">(optional)</span>',
      'f.contact': 'Ansprechpartner',
      'f.email': 'E-Mail (hierhin senden wir den unterzeichneten Vertrag)',
      'f.telefon': 'Telefon <span class="opt">(optional)</span>',
      'co.gen': 'Vertrag zur Unterschrift herunterladen (PDF)',
      'co.genHint': 'Der Vertrag wird sofort aus den obigen Angaben erstellt, auf Rumänisch und nach rumänischem Recht. Unterschreiben Sie ihn elektronisch oder drucken, unterschreiben und scannen Sie ihn als PDF.',
      'co.s2': 'Unterschriebenen Vertrag senden',
      'co.s2text': 'Die Schaltfläche öffnet Ihr E-Mail-Programm mit Empfänger, Betreff und Firmendaten. Hängen Sie den unterschriebenen Vertrag an und senden Sie die E-Mail.',
      'co.send': 'Vertrag zur Gegenzeichnung senden',
      'co.s2fine': 'Falls sich kein E-Mail-Programm öffnet, senden Sie den unterschriebenen Vertrag an <a href="mailto:contact@brateprietene.ro">contact@brateprietene.ro</a>.',
      'co.s3badge': 'Schritt des Vereins',
      'co.s3': 'Sie erhalten den vom Verein unterschriebenen Vertrag',
      'co.s3text': 'Der Verein unterschreibt den Vertrag und schickt ihn an die E-Mail-Adresse aus dem Formular zurück.',
      'co.s3warn': 'Überweisen Sie den Betrag erst, wenn Sie den von beiden Seiten unterschriebenen Vertrag erhalten haben.',
      'co.s4': 'Betrag überweisen',
      'co.s4text': 'Überweisen Sie den Betrag auf das Konto aus dem Vertrag: IBAN RO03 BTRL RONC RT0D E838 3501, Banca Transilvania. Der Betrag wird im gesetzlichen Rahmen über die jährliche Körperschaftsteuererklärung (Formular 101) von der Körperschaftsteuer abgezogen.',
      'co.s4tax': '<strong>Andere Möglichkeit, ohne Zahlung vom Firmenkonto:</strong> Nach Ende des Geschäftsjahres kann das Unternehmen den Betrag aus der geschuldeten Körperschaftsteuer umwidmen, mit dem Formular 177 im SPV (Online-Portal der ANAF) bis zur Frist der Jahreserklärung (in der Regel 25. Juni). Dann überweist die ANAF das Geld, nicht das Unternehmen; der Vertrag wird im Jahr nach dem Steuerjahr geschlossen, dessen Steuer umgewidmet wird, und muss die Zahlung über das Formular 177 vorsehen: Schreiben Sie uns, wir senden Ihnen den passenden Vertrag. Nicht möglich für Unternehmen, die die Mindestumsatzsteuer schulden. Für denselben Betrag gilt nur eine der beiden Möglichkeiten.',
      'co.privacy': 'Ihre Angaben bleiben auf Ihrem Gerät: Der Vertrag wird in Ihrem Browser erstellt, und die E-Mail senden Sie selbst.',

      'sponsors.title': 'An unserer Seite',
      'links.title': 'Hilfreiche Ressourcen',
      'sponsors.lead': 'Organisationen und Unternehmen, die den Verein mit Sponsoringverträgen unterstützen. Vielen Dank!',
      'contact.title': 'Kontakt',
      'contact.phone': 'Telefon',
      'footer.org': '<strong>Verein Brațe Prietene</strong> · Steuernummer (CIF) 54572354 · Rechtspersönlichkeit: Beschluss Nr. 4948/CC/2026, Amtsgericht Cluj-Napoca · Cluj-Napoca, Rumänien',

      'js.readStory': 'Zur Geschichte →',
      'js.loading': 'Wird geladen …',
      'js.ongoing': 'laufend',
      'js.now': 'Hier stehe ich jetzt',
      'js.details': 'Details',
      'js.gallery': 'Galerie',
      'js.ctaText': 'Sie können dieses Projekt mit einer Spende auf das Konto des Vereins unterstützen.',
      'js.ctaButton': 'Projekt unterstützen',
      'js.notFound': 'Projekt nicht gefunden. <a href="./">Zurück zur Startseite</a>',
      'js.loadError': 'Der Inhalt konnte nicht geladen werden. Bitte laden Sie die Seite neu.',
      'js.untranslated': 'Diese Seite ist noch nicht ins Deutsche übersetzt und wird daher auf Rumänisch angezeigt.',
      'tip.Istoric medical': 'Vorgeschichte',
      'tip.Sport': 'Sport',
      'tip.Familie': 'Familie',
      'tip.Tratament': 'Behandlung',
      'tip.Consult': 'Konsultation',
      'tip.Studiu clinic': 'Klinische Studie',
      'tip.Investigație': 'Untersuchung',
      'tip.Etapă importantă': 'Meilenstein',
      'tip.Ce urmează': 'Wie es weitergeht',
      'js.generating': 'Der Vertrag wird erstellt …',
      'js.generated': 'Der Vertrag wurde heruntergeladen. Fahren Sie nach der Unterschrift mit Schritt 2 fort.',
      'js.genError': 'Der Vertrag konnte nicht erstellt werden. Laden Sie die Seite neu und versuchen Sie es noch einmal, oder schreiben Sie uns an ',
      'js.mailOpened': 'Ihr E-Mail-Programm wurde geöffnet. Vergessen Sie nicht, den unterschriebenen Vertrag anzuhängen.'
    },

    // Textele românești din JavaScript (cele din HTML se iau direct din pagină)
    ro: {
      "bank.copyManual": "Selectat: Ctrl+C",
      "copy.cif": "Copiază CIF-ul asociației",
      "trust.cif": "CIF",
      "tr.recon": "Reconciliere",
      "tr.reconUses": "cheltuit + disponibil",
      'art.searchLabel': 'Caută în articole',
      'art.searchPh': 'Caută: screening, fibre, HPV, fumat…',
      'art.clear': 'Șterge căutarea',
      'art.topics': 'Subiecte',
      'art.allTopics': 'Toate',
      'art.older': 'Arată articole mai vechi',
      'art.none': 'Niciun articol nu se potrivește. Încercați alt cuvânt sau alegeți „Toate”.',
      'art.partial': 'Niciun articol nu conține toți termenii. Cele mai apropiate rezultate:',
      'art.one': 'articol găsit',
      'art.many': 'articole găsite',
      'links.page': 'Pagina de resurse',
      'art.homeTitle': 'Articole recente',
      'art.all': 'Toate articolele',
      'art.carousel': 'carusel',
      'art.prev': 'Articolul anterior',
      'art.next': 'Articolul următor',
      'art.pause': 'Oprește derularea automată',
      'art.play': 'Pornește derularea automată',
      'nav.articles': 'Articole',
      'art.title': 'Articole',
      'art.lead': 'Informații despre cancer pe înțelesul tuturor: prevenție, depistare, tratamente și nutriție, cu surse verificate.',
      'art.onlyRo': '',
      'art.back': 'Toate articolele',
      'art.more': 'Alte articole',
      'r230.easy': '<strong>Tu doar completezi și semnezi formularul online.</strong> Restul îl face asociația: îl depunem noi la ANAF, în numele tău. Nu mai trebuie să tipărești, să trimiți sau să depui nimic.',
      'copy.zelleTel': 'Copiază numărul de telefon Zelle',
      'trt.caption': 'Sumele strânse și folosite',
      'trt.asoc': 'Intrat în conturile asociației',
      'trt.zelle': 'Primit direct de Alex prin Zelle',
      'trt.zelleNote': 'nu trece prin conturile asociației',
      'trt.total': 'Total strâns',
      'trt.alexNote': 'include și sumele primite direct prin Zelle',
      'trt.disp': 'Disponibil acum (conturile asociației și Stripe)',
      'trs.updated': 'Actualizat la',
      'trs.spent': 'Cheltuieli',
      'disclaimer.note': '',
      'tr.rates': 'Cursuri BNR din',
      'tr.s.zelle': 'Zelle (direct în contul lui Alex)',
      'privacy.note': '',
      'tr.updated': 'Transparență · actualizat la',
      'tr.lei': 'lei',
      'tr.s.firme': 'Firme și organizații',
      'tr.s.persoane': 'Transferuri bancare',
      'tr.s.impozit': '3,5% din impozit',
      'tr.s.card': 'Card (Stripe)',
      'tr.u.alex': 'Pentru tratamentul lui Alex',
      'tr.u.alti_pacienti': 'Pentru alți pacienți',
      'tr.u.disponibil': 'Disponibil acum',
      'tr.u.administrativ': 'Funcționarea asociației',
      'co.copyMail': 'Copiază adresa',
      'tax.whenClosed': 'Pentru impozitul pe veniturile din {an}, formularul se depune din ianuarie până pe 25 mai {urm}.',
      'tax.whenOpen': 'Termen: 25 mai {an}, pentru impozitul pe veniturile din {prec}.',
      'js.toc': 'Pe această pagină',
      'js.donate': 'Donează',
      'js.share': 'Distribuie povestea',
      'js.copied': 'Link copiat',
      'js.boxTitle': 'Poți ajuta',
      'js.boxText': 'Prin transfer bancar (fără comision) sau cu cardul, în lei, euro sau dolari. Orice sumă contează, la fel și fiecare distribuire.',
      'bank.copy': 'Copiază',
      'bank.copied': 'Copiat',
      'thanks.title': 'Mulțumim pentru donație!',
      'meta.title': 'Asociația Brațe Prietene',
      'lang.label': 'Limba',
      'firms.show': 'Sponsorizare pentru firme',
      'firms.hide': 'Ascunde sponsorizarea pentru firme',
      'js.readStory': 'Citește povestea →',
      'js.loading': 'Se încarcă…',
      'js.ongoing': 'în curs',
      'js.now': 'Aici sunt acum',
      'js.details': 'Detalii',
      'js.gallery': 'Galerie',
      'js.ctaText': 'Poți sprijini acest proiect printr-o donație în contul asociației.',
      'js.ctaButton': 'Susține proiectul',
      'js.notFound': 'Proiectul nu a fost găsit. <a href="./">Înapoi la pagina principală</a>',
      'js.loadError': 'Conținutul nu a putut fi încărcat. Reîncărcați pagina.',
      'js.untranslated': '',
      'js.generating': 'Se generează contractul…',
      'js.generated': 'Contractul a fost descărcat. După ce îl semnați, continuați cu pasul 2.',
      'js.genError': 'Contractul nu a putut fi generat. Reîncărcați pagina și încercați din nou, sau scrieți-ne la ',
      'js.mailOpened': 'S-a deschis aplicația de email. Nu uitați să atașați contractul semnat înainte să trimiteți.'
    }
  };

  const NUME = { ro: 'Română', en: 'English', de: 'Deutsch' };
  // Steaguri desenate (emoji-urile cu steaguri nu apar pe Windows)
  const STEAG = {
    ro: '<svg class="flag" viewBox="0 0 3 2" aria-hidden="true"><rect width="1" height="2" fill="#002B7F"/><rect x="1" width="1" height="2" fill="#FCD116"/><rect x="2" width="1" height="2" fill="#CE1126"/></svg>',
    en: '<svg class="flag" viewBox="0 0 60 30" aria-hidden="true"><clipPath id="fuk"><path d="M0,0 v30 h60 v-30 z"/></clipPath><clipPath id="fuk2"><path d="M30,15 h30 v15 z v15 h-30 z h-30 v-15 z v-15 h30 z"/></clipPath><g clip-path="url(#fuk)"><path d="M0,0 v30 h60 v-30 z" fill="#012169"/><path d="M0,0 L60,30 M60,0 L0,30" stroke="#fff" stroke-width="6"/><path d="M0,0 L60,30 M60,0 L0,30" clip-path="url(#fuk2)" stroke="#C8102E" stroke-width="4"/><path d="M30,0 v30 M0,15 h60" stroke="#fff" stroke-width="10"/><path d="M30,0 v30 M0,15 h60" stroke="#C8102E" stroke-width="6"/></g></svg>',
    de: '<svg class="flag" viewBox="0 0 5 3" aria-hidden="true"><rect width="5" height="1" fill="#000"/><rect y="1" width="5" height="1" fill="#DD0000"/><rect y="2" width="5" height="1" fill="#FFCE00"/></svg>'
  };
  const original = new Map(); // element → { html, attrs }
  const ascultatori = [];

  function stocare(cheie, valoare) {
    try {
      if (valoare === undefined) return localStorage.getItem(cheie);
      localStorage.setItem(cheie, valoare);
    } catch (e) { /* stocare indisponibilă */ }
    return null;
  }

  // Ordinea: ?lang= din adresă → alegerea salvată → limba browserului → română
  function detecteaza() {
    const dinUrl = new URLSearchParams(location.search).get('lang');
    if (LIMBI.includes(dinUrl)) { stocare('lang', dinUrl); return dinUrl; } // limba din link rămâne aleasă și pe paginile următoare
    const salvata = stocare('lang');
    if (LIMBI.includes(salvata)) return salvata;
    // roboții de căutare (Googlebot randează cu browser în engleză) primesc versiunea implicită, română,
    // ca adresa canonică să fie indexată în română; versiunile ?lang=en/de sunt declarate prin hreflang pe paginile traduse
    if (/bot|crawl|spider|slurp|facebookexternalhit|bingpreview/i.test(navigator.userAgent || '')) return 'ro';
    const pref = (navigator.languages || [navigator.language || 'ro']).map((l) => String(l).slice(0, 2).toLowerCase());
    if (pref.includes('ro')) return 'ro'; // românii din diaspora au adesea browserul în altă limbă
    if (pref[0] === 'de') return 'de';
    if (pref[0] === 'en') return 'en';
    return 'ro';
  }

  let limba = detecteaza();

  function t(cheie) {
    const d = DICT[limba] || {};
    if (cheie in d) return d[cheie];
    return (DICT.ro && DICT.ro[cheie]) || '';
  }

  function salveazaOriginal(el) {
    if (original.has(el)) return;
    const attrs = {};
    (el.getAttribute('data-i18n-attr') || '').split(',').forEach((p) => {
      const [a] = p.split(':').map((s) => s.trim());
      if (a) attrs[a] = el.getAttribute(a);
    });
    original.set(el, { html: el.innerHTML, attrs });
  }

  function aplica(radacina) {
    const root = radacina || document;
    root.querySelectorAll('[data-i18n], [data-i18n-attr]').forEach((el) => {
      salveazaOriginal(el);
      const orig = original.get(el);
      const cheie = el.getAttribute('data-i18n');
      if (cheie) {
        const val = limba === 'ro' ? orig.html : (DICT[limba] || {})[cheie];
        if (val !== undefined && el.innerHTML !== val) el.innerHTML = val;
      }
      (el.getAttribute('data-i18n-attr') || '').split(',').forEach((p) => {
        const [a, k] = p.split(':').map((s) => s.trim());
        if (!a || !k) return;
        const val = limba === 'ro' ? orig.attrs[a] : (DICT[limba] || {})[k];
        if (val === null || val === undefined) el.removeAttribute(a); else el.setAttribute(a, val);
      });
    });

    if (!radacina) {
      document.documentElement.lang = limba;
      // Pe paginile traduse (cu hreflang), adresa canonică urmează limba din adresă (?lang=en/de)
      const can = document.querySelector('link[rel="canonical"]');
      const alt = document.querySelector(`link[rel="alternate"][hreflang="${limba}"]`);
      if (can && alt && new URLSearchParams(location.search).get('lang') === limba) can.href = alt.href;
      // Paginile cu titlu propriu: <body data-titlu-cheie="page.x"> → titlul din page.x.title, descrierea din page.x.desc
      const cheiePag = document.body && document.body.dataset.titluCheie;
      if (cheiePag) {
        if (!document.body.dataset.titluRo) document.body.dataset.titluRo = document.title;
        document.title = limba === 'ro' ? document.body.dataset.titluRo : (t(cheiePag + '.title') || document.body.dataset.titluRo);
      }
      // Fără cheie: titlul static din HTML rămâne (paginile de articol sunt doar în română)
      const desc = document.querySelector('meta[name="description"]');
      if (desc) {
        if (!desc.dataset.ro) desc.dataset.ro = desc.content;
        desc.content = limba === 'ro' ? desc.dataset.ro : ((cheiePag && t(cheiePag + '.desc')) || t('meta.description'));
      }
      document.querySelectorAll('.lang-switch button').forEach((b) => {
        b.setAttribute('aria-pressed', String(b.dataset.lang === limba));
      });
      const nav = document.querySelector('.lang-switch');
      if (nav) nav.setAttribute('aria-label', t('lang.label'));
      // Linkurile interne păstrează limba aleasă
      document.querySelectorAll('a[data-i18n-link]').forEach((a) => { a.href = link(a.getAttribute('data-i18n-link')); });
    }
  }

  // Adaugă ?lang= la un link intern (doar pentru engleză și germană)
  function link(href) {
    const u = new URL(href, location.href);
    if (limba === 'ro') u.searchParams.delete('lang'); else u.searchParams.set('lang', limba);
    // cale absolută, ca linkurile să funcționeze și din subfoldere (de ex. /articole/)
    return (u.origin === location.origin ? u.pathname : u.href.split(/[?#]/)[0]) + u.search + u.hash;
  }

  function seteaza(noua) {
    if (!LIMBI.includes(noua) || noua === limba) return;
    limba = noua;
    stocare('lang', noua);
    const u = new URL(location.href);
    if (noua === 'ro') u.searchParams.delete('lang'); else u.searchParams.set('lang', noua);
    history.replaceState(null, '', u.pathname + u.search + u.hash);
    aplica();
    ascultatori.forEach((fn) => { try { fn(limba); } catch (e) { console.error(e); } });
  }

  function comutator() {
    const loc = document.querySelector('header .lang-slot') || document.querySelector('header .wrap');
    if (!loc || loc.querySelector('.lang-switch')) return;
    const nav = document.createElement('nav');
    nav.className = 'lang-switch';
    nav.innerHTML = LIMBI.map((l) => `<button type="button" data-lang="${l}" lang="${l}" title="${NUME[l]}" aria-label="${NUME[l]}" aria-pressed="false">${STEAG[l]}<span>${l.toUpperCase()}</span></button>`).join('');
    nav.addEventListener('click', (e) => {
      const b = e.target.closest('button[data-lang]');
      if (b) seteaza(b.dataset.lang);
    });
    loc.appendChild(nav);
  }

  window.I18N = {
    get lang() { return limba; },
    limbi: LIMBI,
    t,
    link,
    aplica,
    seteaza,
    onChange(fn) { ascultatori.push(fn); }
  };

  function init() { comutator(); aplica(); }
  // Scriptul e încărcat la finalul paginii, deci conținutul există deja: traducem imediat, fără să
  // apară o clipă textul românesc.
  if (document.querySelector('footer')) init(); else document.addEventListener('DOMContentLoaded', init);
})();
