#!/usr/bin/env python3
"""Генератор посадочных страниц moivozvrat.ru.

Запуск из корня репозитория:  python3 tools/build_landings.py
Создаёт папки вида /alfa/index.html, /dopuslugi/pravokard/index.html и sitemap.xml.
Тексты страниц правятся в списке PAGES ниже, после правки — запустить скрипт снова.
"""
import html, os, re, datetime, subprocess
from page_details import DETAILS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://moivozvrat.ru"
COUNTER = "114915150"
TG = "https://t.me/moivozvrat_bot"
E = html.escape
MONTHS = ["января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа", "сентября", "октября", "ноября", "декабря"]
# Яндекс: адреса с рекламными метками — та же страница. Остальные поисковики строку пропускают.
CLEAN_PARAM = "Clean-param: utm_source&utm_medium&utm_campaign&utm_content&utm_term&yclid"

# ---------- общие блоки текста ----------
COMMON_FAQ = [
    ("Сколько стоит?", "Проверка документов и предварительный расчёт бесплатны. Если решите действовать, в боте можно заказать персональную инструкцию с готовым заявлением. Бот покажет цену до оплаты."),
    ("Кто подаёт заявление?", "Заявление отправляете вы — бот подготовит текст, список приложений и подскажет, куда и как подать. Решение о выплате принимает банк, страховая или исполнитель услуги."),
    ("Что с моими документами?", "Бот запросит согласие на обработку данных. Условия хранения описаны в политике обработки данных."),
]
STEPS = [
    ("Пришлите документы в бот", "Полис, кредитный договор или выписку — достаточно фото или PDF. Если чего-то не хватает, бот подскажет, что запросить."),
    ("Получите разбор и сумму", "ИИ определит основание для возврата, проверит сроки и посчитает предварительную сумму. Бесплатно."),
    ("Отправьте заявление", "По желанию — персональная инструкция: адресат, формулировка требования, приложения и порядок подачи."),
]
TRUST = [("Бесплатно", "расчёт и проверка документов"), ("3 минуты", "до предварительной суммы"), ("Без звонков", "всё в Telegram или Max"), ("Любой банк", "и любая страховая в России")]

def bank_page(slug, name, gen, ins, extra_points=(), extra_text="", blog=None, faq=()):
    """Страница банка. name — именительный, gen — «в Альфа-Банке», ins — страховые."""
    ins_txt = f" Чаще всего страхование оформлено через {ins}." if ins else ""
    return dict(
        slug=slug, kind="bank", tag=f"Банк: {name}",
        title=f"Как вернуть страховку по кредиту {gen} — расчёт за 3 минуты",
        desc=f"Возврат страховки по кредиту {gen}: при досрочном погашении, в период охлаждения и по кредитной карте. Бесплатный расчёт суммы и готовое заявление.",
        h1=f"Вернуть страховку {gen}", h1span="по кредиту и кредитке",
        intro=f"Закрыли кредит досрочно, оформили его недавно или платите за страховку по кредитной карте — проверим документы и посчитаем, сколько можно вернуть.",
        points=["Досрочное погашение — возврат за неиспользованный срок", "До 30 дней после оформления — вся сумма", *extra_points],
        calc="prop",
        cases=[
            ("Закрыли кредит досрочно", f"Если кредит {gen} погашен полностью и раньше срока, часть страховой премии за оставшееся время защиты можно вернуть. Нужна справка о закрытии кредита."),
            ("Оформили кредит недавно", "От добровольной страховки, связанной с потребительским кредитом, можно отказаться в течение 30 календарных дней и вернуть всю сумму. Проверьте, не изменится ли ставка."),
            ("Страховка по кредитной карте", "Ежемесячную плату за страхование кредитной карты обычно можно отключить. Бот подскажет, как это сделать и что можно вернуть."),
        ],
        text=f"<p>{E(name)} подключает страхование к кредитам по индивидуальным полисам и через коллективные программы.{E(ins_txt)} От вида договора зависит, кому писать: по индивидуальному полису — в страховую, по коллективной программе — тому, кто подключал, то есть банку.</p>{extra_text}"
             "<p>Бот попросит фото полиса или заявления о подключении и кредитного договора, определит вид страхования и подготовит заявление нужному адресату.</p>",
        faq=list(faq), blog=blog or [("Пошаговая инструкция по возврату", "blog/kak-vernut-strakhovku-po-kreditu.html"), ("Возврат после погашения кредита", "blog/dosrochnoe-pogashenie.html"), ("Коллективное страхование", "blog/kollektivnoe-strakhovanie.html")],
    )

def insurer_page(slug, name, gen, extra_points=(), faq=()):
    return dict(
        slug=slug, kind="insurer", tag=f"Страховая: {name}",
        title=f"Возврат страховки {gen}: отказ и расторжение договора по кредиту",
        desc=f"Как вернуть деньги за страховку {gen} по кредиту: отказ в период охлаждения, возврат при досрочном погашении. Бесплатный расчёт и готовое заявление.",
        h1=f"Вернуть деньги за страховку", h1span=gen,
        intro=f"Полис {gen} оформили вместе с кредитом? Проверим договор, посчитаем сумму и подготовим заявление об отказе или расторжении.",
        points=["Отказ в течение 30 дней — вся премия", "Досрочное погашение — часть премии", *extra_points],
        calc="cool",
        cases=[
            ("Полис оформлен недавно", "В течение 30 календарных дней можно отказаться от добровольного страхования, связанного с потребительским кредитом, и вернуть всю премию, если не было страхового случая."),
            ("Кредит закрыт досрочно", "При полном досрочном погашении возвращают часть премии пропорционально неиспользованному сроку защиты, если страхование обеспечивало кредит."),
            ("Хотите расторгнуть позже", "Если сроки прошли и кредит действует, возврат зависит от правил страхования. Бот проверит условия вашего полиса."),
        ],
        text=f"<p>Заявление по индивидуальному полису направляют в страховую компанию, по коллективной программе — банку, через который вас подключили. Бот определит адресата по вашим документам.</p>",
        faq=list(faq), blog=[("Период охлаждения: как отказаться", "blog/period-okhlazhdeniya.html"), ("Заявление на возврат страховки", "blog/zayavlenie-na-vozvrat.html"), ("Если отказали в возврате", "blog/otkaz-banka-ili-strakhovoy.html")],
    )

def dop_page(slug, name, what, h1, h1span, points, text, faq=(), title=None, desc=None):
    return dict(
        slug=f"dopuslugi/{slug}", kind="dop", tag="Навязанные услуги",
        title=title or f"Как вернуть деньги за {name} — заявление и расчёт",
        desc=desc or f"{what} Как отказаться и вернуть деньги за {name}: сроки, кому писать, сколько вернут. Бесплатная проверка и готовое заявление.",
        h1=h1, h1span=h1span,
        intro=what + " Проверим документы и подготовим заявление на возврат.",
        points=points, calc="dop",
        cases=[
            ("Прошло меньше 30 дней", "Если услуга оформлена вместе с кредитом, в течение 30 календарных дней можно отказаться и вернуть плату за вычетом фактически оказанной части."),
            ("Прошло больше 30 дней", "Отказаться от услуги можно и позже — по общему правилу потребитель оплачивает только фактические расходы исполнителя."),
            ("Не давали согласия", "Если услугу подключили без вашего согласия, можно требовать возврата всей суммы. Обязанность доказать согласие лежит на исполнителе."),
        ],
        text=text, faq=list(faq),
        blog=[("Дополнительные услуги к кредиту", "blog/dopolnitelnye-uslugi.html"), ("Если отказали в возврате", "blog/otkaz-banka-ili-strakhovoy.html")],
    )

PAGES = [
    # ---------- ситуации ----------
    dict(slug="dosrochno", kind="situation", tag="Досрочное погашение",
         title="Вернуть страховку после досрочного погашения кредита — расчёт суммы",
         desc="Погасили кредит досрочно? Узнайте за 3 минуты, сколько страховой премии можно вернуть за неиспользованный срок. Бесплатный расчёт и готовое заявление.",
         h1="Закрыли кредит досрочно?", h1span="Верните часть страховки",
         intro="При полном досрочном погашении часть страховой премии за неиспользованный срок защиты можно вернуть. Посчитаем сумму и подготовим заявление.",
         points=["Возврат пропорционально оставшемуся сроку", "Деньги — до 7 рабочих дней после заявления", "Обратиться можно и после закрытия кредита"],
         calc="prop",
         cases=[("Кредит закрыт полностью", "Правило работает при полном досрочном погашении, если страхование обеспечивало кредит. Частичное погашение само по себе возврат не запускает."),
                ("Нужна справка банка", "Возьмите справку о полном исполнении обязательств и нулевой задолженности — её прикладывают к заявлению."),
                ("Кому писать", "По индивидуальному полису — в страховую, по коллективной программе — банку или тому, кто подключал. Бот определит по документам.")],
         text="<p>Пропорциональный возврат по специальным нормам закона о потребительском кредите действует для договоров с 1 сентября 2020 года. Возвращают часть премии за время, когда защита уже не нужна: из суммы удерживают премию за прошедший срок.</p><p>Пример: полис на 36 месяцев за 60 000 ₽, кредит закрыли через 12 месяцев — можно вернуть около 40 000 ₽.</p>",
         faq=[("Можно ли вернуть страховку, если кредит закрыт давно?", "Да, часто это возможно и после закрытия кредита. Бот проверит даты и условия вашего полиса."),
              ("А если кредит выплачен по графику?", "Закрытие в последнюю дату графика не даёт права на пропорциональный возврат — защита уже отработала весь срок.")],
         blog=[("Можно ли вернуть страховку после погашения", "blog/dosrochnoe-pogashenie.html"), ("Коллективное страхование", "blog/kollektivnoe-strakhovanie.html"), ("Заявление на возврат", "blog/zayavlenie-na-vozvrat.html")]),
    dict(slug="otkaz", kind="situation", tag="Период охлаждения",
         title="Отказ от страховки по кредиту в период охлаждения — вернуть всю сумму",
         desc="Оформили кредит со страховкой? В течение 30 дней можно отказаться и вернуть всю премию. Проверьте срок и получите заявление за 3 минуты.",
         h1="Отказаться от страховки", h1span="и вернуть всю сумму",
         intro="От добровольной страховки, связанной с потребительским кредитом, можно отказаться в течение 30 календарных дней. Проверим срок, ставку и подготовим заявление.",
         points=["30 календарных дней на отказ", "Возвращают всю уплаченную сумму", "Деньги — до 7 рабочих дней"],
         calc="cool",
         cases=[("Индивидуальный полис", "Срок считают со дня заключения договора страхования. Отказ направляют в страховую компанию."),
                ("Коллективная программа", "Срок идёт со дня согласия на подключение. Заявление подают банку или тому, кто подключал."),
                ("Проверьте ставку", "Иногда ставка по кредиту зависит от страховки. Бот сравнит возврат с изменением платежа, чтобы отказ был выгодным.")],
         text="<p>Период охлаждения — это 30 календарных дней, в течение которых можно отказаться от добровольного страхования по потребительскому кредиту. Если не было событий с признаками страхового случая, возвращают всю уплаченную премию, а при коллективной программе — всю сумму за подключение.</p><p>Для страхования предмета ипотеки это правило не применяется — бот подскажет, что можно сделать в вашем случае.</p>",
         faq=[("Что если 30 дней уже прошли?", "Остаются другие основания: возврат части премии при досрочном погашении, оспаривание навязанной услуги. Бот проверит, что подходит."),
              ("Повысят ли ставку?", "Только если это прямо предусмотрено кредитным договором. Бот найдёт это условие в документах и посчитает выгоду.")],
         blog=[("Период охлаждения подробно", "blog/period-okhlazhdeniya.html"), ("Коллективное страхование", "blog/kollektivnoe-strakhovanie.html"), ("Как вернуть страховку пошагово", "blog/kak-vernut-strakhovku-po-kreditu.html")]),
    dict(slug="kreditnaya-karta", kind="situation", tag="Кредитная карта",
         title="Как отключить страховку по кредитной карте и вернуть деньги",
         desc="Каждый месяц списывают плату за страхование кредитной карты? Разберём, как отключить и что можно вернуть — Сбербанк, Альфа-Банк, Т-Банк и другие.",
         h1="Платите за страховку", h1span="по кредитной карте?",
         intro="Ежемесячную плату за страхование или «программу защиты» по кредитке обычно можно отключить, а за первые 30 дней — вернуть. Подскажем как.",
         points=["Отключение платной программы", "Возврат списаний за первые 30 дней", "Сбербанк, Альфа-Банк, Т-Банк, ВТБ и другие"],
         calc="cool",
         cases=[("Нашли списание в выписке", "Платёж может называться «страхование», «программа защиты» или «комиссия за организацию страхования». Бот поможет понять, что это."),
                ("Подключили недавно", "В течение 30 дней с даты согласия можно отказаться и вернуть уплаченное."),
                ("Не соглашались", "Если программу подключили без согласия, можно требовать вернуть все списания.")],
         text="<p>По кредитным картам страхование обычно оформляют как подключение к коллективной программе с ежемесячной платой. Отказаться от неё можно, а за период охлаждения — вернуть уплаченное. Для этого нужно заявление банку, иногда достаточно отключить услугу в приложении.</p>",
         faq=[], blog=[("Коллективное страхование", "blog/kollektivnoe-strakhovanie.html"), ("Дополнительные платежи", "blog/dopolnitelnye-uslugi.html")]),
    dict(slug="avtokredit", kind="situation", tag="Автокредит",
         title="Возврат страховки и допуслуг по автокредиту — расчёт и заявление",
         desc="Как вернуть страховку жизни, GAP и допуслуги автосалона по автокредиту: досрочное погашение, отказ в течение 30 дней. Бесплатный расчёт.",
         h1="Вернуть деньги", h1span="по автокредиту",
         intro="Страхование жизни, GAP, «помощь на дорогах», продлённая гарантия — проверим, от чего можно отказаться и сколько вернуть.",
         points=["Страхование жизни и GAP", "Допуслуги автосалона и сертификаты", "Досрочное погашение автокредита"],
         calc="prop",
         cases=[("Закрыли автокредит досрочно", "Часть премии по страховке, обеспечивавшей кредит, можно вернуть за неиспользованный срок."),
                ("Купили машину недавно", "От добровольной страховки и допуслуг, оформленных с кредитом, можно отказаться в течение 30 дней."),
                ("Навязали допуслуги", "Карты помощи на дорогах, продлённые гарантии и сертификаты часто можно вернуть и позже — с удержанием фактических расходов.")],
         text="<p>В автокредит часто включают сразу несколько платных продуктов: страхование жизни, GAP, сертификаты техпомощи и продлённые гарантии. По каждому — свои правила и свой адресат заявления. Бот разберёт договор и выпишет, что и у кого требовать.</p>",
         faq=[("Не потеряю ли скидку на машину?", "Иногда скидку дают за покупку допуслуг. Бот проверит условия и посчитает, что выгоднее."),],
         blog=[("Страховка по автокредиту", "blog/avtokredit.html"), ("Дополнительные услуги", "blog/dopolnitelnye-uslugi.html")]),
    dict(slug="ipoteka", kind="situation", tag="Ипотека",
         title="Возврат страховки по ипотеке после погашения — что можно вернуть",
         desc="Погасили ипотеку досрочно? Разберём, какую страховку можно вернуть: жизнь и здоровье, титул. Бесплатная проверка полиса.",
         h1="Погасили ипотеку?", h1span="Проверим страховку",
         intro="По ипотеке страхование обычно оплачивают раз в год. После погашения можно вернуть часть премии за неиспользованный период — проверим ваш полис.",
         points=["Страхование жизни и здоровья", "Возврат за неиспользованный период", "Бесплатная проверка полиса"],
         calc="prop",
         cases=[("Ипотека погашена", "Проверьте, оплачен ли полис на период после погашения. За неиспользованные месяцы возможен возврат."),
                ("Страхование квартиры", "Страхование предмета ипотеки обязательно по закону, правило о 30 днях к нему не применяется."),
                ("Сбербанк и другие банки", "Порядок зависит от правил страхования — бот найдёт нужный пункт.")],
         text="<p>Ипотечную страховку чаще всего продлевают ежегодно, поэтому сумма возврата обычно равна части годовой премии. Если полис оплачен на весь срок, сумма может быть заметно больше.</p>",
         faq=[], blog=[("Страховка по ипотеке", "blog/ipoteka.html"), ("Возврат после погашения", "blog/dosrochnoe-pogashenie.html")]),

    # ---------- банки ----------
    bank_page("alfa", "Альфа-Банк", "в Альфа-Банке", "«АльфаСтрахование» и «АльфаСтрахование-Жизнь»",
              extra_points=["АльфаСтрахование и АльфаСтрахование-Жизнь"],
              extra_text="<p>Отдельно проверяем «комиссию за организацию страхования» по кредитным картам — это плата за подключение к программе, от неё можно отказаться.</p>",
              faq=[("Можно ли вернуть страховку Альфа-Банка без повышения ставки?", "Зависит от условий кредитного договора. Бот найдёт пункт о ставке и посчитает, выгоден ли отказ."),
                   ("Куда писать — в банк или в АльфаСтрахование?", "По индивидуальному полису — в страховую, по коллективной программе — в банк. Бот определит по документам.")],
              blog=[("Комиссия за организацию страхования: как отключить", "blog/komissiya-za-organizatsiyu-strakhovaniya-alfa-bank.html"), ("Пошаговая инструкция по возврату", "blog/kak-vernut-strakhovku-po-kreditu.html"), ("Возврат после погашения кредита", "blog/dosrochnoe-pogashenie.html")]),
    bank_page("sber", "Сбербанк", "в Сбербанке", "«Сбербанк страхование жизни»",
              extra_points=["Отключение страховки по кредитной карте Сбера"],
              faq=[("Можно ли вернуть страховку через Сбербанк Онлайн?", "Иногда отказ можно оформить в приложении. Бот подскажет, где это сделать, или подготовит письменное заявление.")],
              blog=[("Как вернуть страховку в Сбербанке", "blog/sberbank.html"), ("Возврат после погашения", "blog/dosrochnoe-pogashenie.html"), ("Коллективное страхование", "blog/kollektivnoe-strakhovanie.html")]),
    bank_page("vtb", "ВТБ", "в ВТБ", "«СОГАЗ»",
              extra_points=["Опции к кредиту ВТБ — проверим отдельно"],
              extra_text="<p>Кроме страховки к кредиту ВТБ могут подключать платные опции. Если в договоре есть дополнительная услуга — бот проверит, можно ли от неё отказаться.</p>"),
    bank_page("sovcombank", "Совкомбанк", "в Совкомбанке", ""),
    bank_page("tbank", "Т-Банк", "в Т-Банке", "",
              extra_points=["Плата за программу страховой защиты по кредитке"]),
    bank_page("mts", "МТС Банк", "в МТС Банке", ""),
    bank_page("otp", "ОТП Банк", "в ОТП Банке", ""),
    bank_page("pochta-bank", "Почта Банк", "в Почта Банке", ""),
    bank_page("renessans", "Ренессанс Кредит", "в Ренессанс Кредит", "«Ренессанс Жизнь»"),
    bank_page("gazprombank", "Газпромбанк", "в Газпромбанке", ""),
    bank_page("psb", "ПСБ", "в ПСБ", ""),
    bank_page("rosselkhozbank", "Россельхозбанк", "в Россельхозбанке", ""),

    # ---------- страховые ----------
    insurer_page("strakhovye/rosgosstrakh", "Росгосстрах", "Росгосстрах"),
    insurer_page("strakhovye/sogaz", "СОГАЗ", "СОГАЗ"),
    insurer_page("strakhovye/renessans-zhizn", "Ренессанс Жизнь", "«Ренессанс Жизнь»"),
    insurer_page("strakhovye/ingosstrakh", "Ингосстрах", "Ингосстрах"),
    insurer_page("strakhovye/vsk", "ВСК", "ВСК"),
    insurer_page("strakhovye/kapital-life", "Капитал Лайф", "«Капитал Лайф»"),
    insurer_page("strakhovye/maks", "МАКС", "МАКС"),
    insurer_page("strakhovye/alfastrakhovanie", "АльфаСтрахование", "«АльфаСтрахование-Жизнь»"),
    insurer_page("strakhovye/sber-strakhovanie-zhizni", "Сбербанк страхование жизни", "«Сбербанк страхование жизни»"),
    insurer_page("strakhovye/sovcombank-strakhovanie", "Совкомбанк страхование", "«Совкомбанк страхование»"),
    insurer_page("strakhovye/vtb-strakhovanie", "ВТБ Страхование", "«ВТБ Страхование»"),
    insurer_page("strakhovye/t-strakhovanie", "Т-Страхование", "«Т-Страхование»"),
    insurer_page("strakhovye/absolut-strakhovanie", "Абсолют Страхование", "«Абсолют Страхование»"),

    # ---------- допуслуги ----------
    dop_page("pomosch-ryadom", "сертификат «Помощь рядом»",
             "Сертификат «Помощь рядом» часто оформляют вместе с кредитом как платную программу дистанционных консультаций.",
             "Вернуть деньги", "за «Помощь рядом»",
             ["Отказ от сертификата в любой момент", "За первые 30 дней — почти вся сумма", "Готовое заявление исполнителю"],
             "<p>Найдите в документах название исполнителя и стоимость сертификата — они указаны в договоре или чеке. Заявление об отказе направляют исполнителю услуги. Если он не вернул деньги в срок, по закону о потребительском кредите можно обратиться к банку-кредитору.</p>"),
    dop_page("pravokard", "сертификат «Правокард»",
             "«Правокард» — платный сертификат юридической помощи, который часто продают при оформлении кредита или покупке авто.",
             "Вернуть деньги", "за «Правокард»",
             ["Отказ от сертификата юрпомощи", "Возврат за неоказанные услуги", "Заявление за 3 минуты"],
             "<p>Сертификат — это договор оказания услуг. От него можно отказаться, оплатив только фактически оказанные услуги. Если вы ими не пользовались, возможен возврат почти всей суммы.</p>"),
    dop_page("vtb-maksimum-vygody", "опцию «Максимум выгоды» ВТБ",
             "«Максимум выгоды» — платная опция, которую подключают к кредиту ВТБ.",
             "Отключить", "«Максимум выгоды» ВТБ",
             ["Разберём условия опции", "Посчитаем, выгодно ли отключать", "Заявление на возврат"],
             "<p>Перед отказом важно понять, как опция влияет на ставку и платёж. Бот найдёт условия в кредитном договоре, сравнит варианты и подскажет, как отключить опцию и вернуть плату.</p>",
             title="«Максимум выгоды» ВТБ: как отключить и вернуть деньги"),
    dop_page("komissiya-za-strakhovanie", "комиссию за организацию страхования",
             "«Комиссия за организацию страхования» — плата за подключение к программе страхования, чаще всего по кредитной карте.",
             "Комиссия за", "организацию страхования",
             ["Что это за платёж и как отключить", "Возврат за первые 30 дней", "Альфа-Банк и другие банки"],
             "<p>Такую комиссию обычно списывают ежемесячно, пока действует подключение к программе. Её можно отключить, а за период охлаждения — вернуть уплаченное. Если согласия на подключение не было, можно требовать вернуть все списания.</p><p>Тарифы, сроки и порядок отказа в одном банке разобрали в статье <a href='../../blog/komissiya-za-organizatsiyu-strakhovaniya-alfa-bank.html'>о комиссии в Альфа-Банке</a>.</p>",
             title="Комиссия за организацию страхования: как отключить и вернуть деньги"),
    dop_page("ring-siti", "услуги «Ринг-Сити»",
             "Карты «Ринг-Сити» — сервисные программы и продлённые гарантии, которые часто продают в автосалоне вместе с автокредитом.",
             "Вернуть деньги", "за «Ринг-Сити»",
             ["Продлённая гарантия и помощь на дорогах", "Отказ и расторжение договора", "Возврат за неоказанные услуги"],
             "<p>Это договор оказания услуг или независимая гарантия — от вида договора зависит порядок возврата. Бот разберёт документы автосалона и подготовит заявление.</p>"),
    dop_page("pomosch-na-dorogah", "«помощь на дорогах» и GAP",
             "«Помощь на дорогах», GAP и карты техпомощи часто включают в автокредит отдельной строкой.",
             "Вернуть деньги", "за допы автосалона",
             ["Помощь на дорогах и карты техпомощи", "GAP-страхование", "Продлённые гарантии"],
             "<p>Найдите в договоре купли-продажи и кредитном договоре все платные продукты сверх цены автомобиля. По каждому бот определит исполнителя, сроки и сумму возврата.</p>",
             title="Как вернуть деньги за помощь на дорогах, GAP и допы автосалона"),
    dop_page("nezavisimaya-garantiya", "независимую гарантию",
             "Независимую гарантию часто оформляют при автокредите как платную услугу третьей компании.",
             "Вернуть деньги", "за независимую гарантию",
             ["Разберём договор гарантии", "Отказ до наступления случая", "Заявление исполнителю"],
             "<p>Если гарантия так и не понадобилась, от неё можно попытаться отказаться и вернуть деньги. Бот проверит условия договора и подготовит обращение.</p>"),
]

# ---------- шаблон ----------
def rel(depth, path):
    return "../" * depth + path

def cta(depth, placement, label="Узнать сумму возврата"):
    return f'<a class="button button-primary" href="{TG}" data-goal="telegram_open" data-placement="{placement}">{E(label)} <span class="cta-arrow" aria-hidden="true">→</span></a>'

# Отзывы клиентов. Новый отзыв — новая запись в списке, затем пересобрать страницы
# и вручную обновить блок на главной (index.html).
REVIEWS = [
    {"video": "static/reviews/ignatovich.mp4", "poster": "static/reviews/ignatovich.webp",
     "name": "Игнатович Наталья Юрьевна", "date": "10 декабря 2026",
     "quote": "С помощью чата МойВозврат мне Сбербанк вернул 28 470 руб за неиспользованную страховку"},
]

def reviews_html(depth):
    cards = "".join(
        f'<figure class="review-card"><video class="review-video" controls playsinline preload="none" '
        f'poster="{rel(depth, rv["poster"])}" width="540" height="960">'
        f'<source src="{rel(depth, rv["video"])}" type="video/mp4"></video>'
        f'<figcaption><blockquote>«{E(rv["quote"]).replace(" 470 ", "&nbsp;470&nbsp;")}»</blockquote><strong>{E(rv["name"])}</strong><span>Возврат получен {E(rv["date"])}</span></figcaption></figure>'
        for rv in REVIEWS)
    return ('<section id="reviews" class="landing-section reviews">\n'
            '    <div class="section-title"><h2>Отзывы клиентов</h2><p>Люди, которые уже вернули деньги с помощью сервиса.</p></div>\n'
            f'    <div class="review-grid">{cards}</div>\n'
            '  </section>')

def calc_html(mode, slug, depth):
    pl = "lp_" + slug.replace("/", "_") + "_calc"
    if mode == "prop":
        fields = """<label>Сумма страховки, ₽<input name="premium" inputmode="numeric" value="60000"></label>
        <div class="calc-row"><label>Срок полиса, мес.<input name="total" inputmode="numeric" value="36"></label>
        <label>Кредит закрыли через, мес.<input name="used" inputmode="numeric" value="12"></label></div>"""
        title, sub = "Сколько можно вернуть", "Предварительный расчёт при досрочном погашении."
    elif mode == "cool":
        fields = """<label>Дата оформления страховки<input name="date" type="date"></label>
        <label>Сумма страховки, ₽ (если знаете)<input name="amount" inputmode="numeric" placeholder="например, 45000"></label>"""
        title, sub = "Успеваете ли вы в срок", "Проверим 30 дней периода охлаждения."
    else:
        fields = """<label>Дата оформления услуги<input name="date" type="date"></label>
        <label>Стоимость услуги, ₽<input name="amount" inputmode="numeric" placeholder="например, 80000"></label>"""
        title, sub = "Что можно вернуть", "Проверим сроки отказа от услуги."
    return f"""<div class="calc" data-mode="{mode}" data-placement="{pl}">
      <h2>{title}</h2><p>{sub}</p>
      <div class="calc-fields">{fields}</div>
      <div class="calc-out" aria-live="polite"><small></small><strong></strong><span></span></div>
      {cta(depth, pl, "Получить точный расчёт")}
      <p class="calc-note">Оценка примерная. Точную сумму бот посчитает по вашим документам — бесплатно.</p>
    </div>"""

NAV_GROUPS = {
    "situation": [("dosrochno", "Досрочное погашение"), ("otkaz", "Период охлаждения"), ("kreditnaya-karta", "Кредитная карта"), ("avtokredit", "Автокредит"), ("ipoteka", "Ипотека")],
    "bank": [("alfa", "Альфа-Банк"), ("sber", "Сбербанк"), ("vtb", "ВТБ"), ("sovcombank", "Совкомбанк"), ("tbank", "Т-Банк"), ("mts", "МТС Банк"), ("otp", "ОТП Банк"), ("pochta-bank", "Почта Банк"), ("renessans", "Ренессанс"), ("gazprombank", "Газпромбанк"), ("psb", "ПСБ"), ("rosselkhozbank", "Россельхозбанк")],
    "insurer": [(p["slug"], p["tag"].split(": ")[1]) for p in PAGES if p["kind"] == "insurer"],
    "dop": [(p["slug"], p["h1span"].strip("«»").replace("за ", "").capitalize() if False else p["tag"]) for p in []],
}
NAV_GROUPS["dop"] = [("dopuslugi/pomosch-ryadom", "«Помощь рядом»"), ("dopuslugi/pravokard", "«Правокард»"), ("dopuslugi/vtb-maksimum-vygody", "«Максимум выгоды» ВТБ"), ("dopuslugi/komissiya-za-strakhovanie", "Комиссия за страхование"), ("dopuslugi/ring-siti", "«Ринг-Сити»"), ("dopuslugi/pomosch-na-dorogah", "Помощь на дорогах и GAP"), ("dopuslugi/nezavisimaya-garantiya", "Независимая гарантия")]
GROUP_TITLE = {"situation": "Другие ситуации", "bank": "Ваш банк", "insurer": "Ваша страховая", "dop": "Другие навязанные услуги"}

def nb(s):
    """Неразрывные пробелы внутри сумм и перед ₽."""
    return re.sub(r"(?<=\d) (?=\d{3}(?!\d)|₽)", "\u00a0", s)

def details_html(d, r):
    """Уникальные разделы страницы из page_details.py."""
    if not d: return ""
    body = "".join(f'<section class="landing-section lp-text">\n    <div class="section-title"><h2>{E(t)}</h2></div>\n    {re.sub(r"{r:([^}]*)}", lambda m: r(m[1]), nb(h))}\n  </section>\n\n  ' for t, h in d["sections"])
    y, m, day = d["date"].split("-")
    return body + f'<p class="lp-updated">Обновлено <time datetime="{d["date"]}">{int(day)} {MONTHS[int(m) - 1]} {y} года</time>. Это общая информация, а не решение банка или страховой: сверяйте условия со своим договором.</p>\n\n  '

def render(p):
    slug = p["slug"]; depth = slug.count("/") + 1; r = lambda x: rel(depth, x)
    pl = "lp_" + slug.replace("/", "_")
    url = f"{SITE}/{slug}/"
    points = "".join(f"<li>{E(x)}</li>" for x in p["points"])
    cases = "".join(f'<div class="case-card"><h3>{E(t)}</h3><p>{E(d)}</p></div>' for t, d in p["cases"])
    steps = "".join(f"<li><div><h3>{E(t)}</h3><p>{E(d)}</p></div></li>" for t, d in STEPS)
    trust = "".join(f"<div><strong>{E(a)}</strong><span>{E(b)}</span></div>" for a, b in TRUST)
    d = DETAILS.get(slug)
    faq_items = ([(q, nb(a)) for q, a in d["faq"]] if d else []) + p["faq"] + COMMON_FAQ
    page_ld = f'\n  <script type="application/ld+json">{{"@context":"https://schema.org","@type":"WebPage","url":"{url}","dateModified":"{d["date"]}"}}</script>' if d else ""
    faq = "".join(f"<details><summary>{E(q)}</summary><p>{E(a)}</p></details>" for q, a in faq_items)
    blog = "".join(f'<a href="{r(h)}"><span>{E(t)}</span><span class="cta-arrow" aria-hidden="true">→</span></a>' for t, h in p["blog"])
    grp = NAV_GROUPS[p["kind"]]
    chips = "".join(f'<a href="{r(s + "/")}"' + (' aria-current="page"' if s == slug else "") + f">{E(n)}</a>" for s, n in grp)
    other = "situation" if p["kind"] != "situation" else "bank"
    chips2 = "".join(f'<a href="{r(s + "/")}">{E(n)}</a>' for s, n in NAV_GROUPS[other])
    faq_ld = ",".join('{"@type":"Question","name":%s,"acceptedAnswer":{"@type":"Answer","text":%s}}' % (jsonstr(q), jsonstr(a)) for q, a in faq_items)
    return f"""<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#f7f5ef">
  <title>{E(p["title"])} — Мой Возврат</title>
  <meta name="description" content="{E(p["desc"])}">
  <meta property="og:title" content="{E(p["title"])}">
  <meta property="og:description" content="{E(p["desc"])}">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{SITE}/static/articles/dogovor.jpg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <link rel="canonical" href="{url}">
  <link rel="icon" href="{r("static/favicon.ico")}" sizes="any">
  <link rel="icon" href="{r("static/favicon.png")}" type="image/png" sizes="192x192">
  <link rel="apple-touch-icon" href="{r("static/apple-touch-icon.png")}">
  <link rel="stylesheet" href="{r("static/style.css")}">
  <link rel="stylesheet" href="{r("static/landing.css")}">
  <link rel="stylesheet" href="{r("static/lp.css")}">
  <script defer src="{r("static/attribution.js")}"></script>
  <script defer src="{r("static/messenger.js")}"></script>
  <script defer src="{r("static/metrika.js")}" data-counter="{COUNTER}"></script>
  <script defer src="{r("static/calc.js")}"></script>
  <script type="application/ld+json">{{"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{faq_ld}]}}</script>
  <script type="application/ld+json">{{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{{"@type":"ListItem","position":1,"name":"Главная","item":"{SITE}/"}},{{"@type":"ListItem","position":2,"name":{jsonstr(p["title"])},"item":"{url}"}}]}}</script>{page_ld}
</head>
<body>
<header class="site-header wrap">
  <a class="brand" href="{r("")}" aria-label="Мой Возврат, на главную"><img class="brand-icon" src="{r("static/brand-mark.png")}" width="38" height="38" alt=""> Мой Возврат</a>
  <nav class="site-nav home-nav" aria-label="Навигация по сайту">
    <a href="#how">Как помогаем</a><a href="#reviews">Отзывы</a><a href="#faq">Вопросы</a><a class="nav-blog" href="{r("blog/")}">Блог</a>
  </nav>
  <div class="header-action">{cta(depth, pl + "_header", "Начать возврат").replace("button-primary", "button-outline")}</div>
</header>

<main class="wrap landing lp">
  <section class="hero" aria-labelledby="headline">
    <div class="hero-copy">
      <ul class="lp-crumbs" aria-label="Раздел"><li><a href="{r("")}">Главная</a></li><li>{E(p["tag"])}</li></ul>
      <h1 id="headline">{E(p["h1"])} <span>{E(p["h1span"])}</span></h1>
      <p class="hero-intro">{E(p["intro"])}</p>
      <ul class="lp-points">{points}</ul>
      {cta(depth, pl + "_hero")}
      <p class="hero-note">Проверка документов и предварительный расчёт бесплатны.</p>
    </div>
    {calc_html(p["calc"], slug, depth)}
  </section>

  <div class="lp-trust">{trust}</div>

  <section class="landing-section">
    <div class="section-title"><h2>Когда можно вернуть деньги</h2><p>Выберите ситуацию, похожую на вашу.</p></div>
    <div class="case-grid">{cases}</div>
  </section>

  <section class="landing-section lp-text">
    <div class="section-title"><h2>Что важно знать</h2></div>
    {p["text"]}
    <p class="lp-warn">Не уверены, какой у вас договор? Пришлите фото документов — бот сам определит вид страхования или услуги, адресата и сроки.</p>
  </section>

  {details_html(d, r)}<section id="how" class="landing-section process">
    <div class="section-title"><h2>Как это работает</h2><p>Всё делает ИИ-помощник в Telegram или Max — без звонков и ожидания.</p></div>
    <div class="process-layout">
      <ol class="steps">{steps}</ol>
      <div class="process-action">
        <h3>Начните с проверки документов</h3>
        <p>Откройте бот и расскажите, когда оформили или закрыли кредит.</p>
        {cta(depth, pl + "_process", "Начать возврат")}
      </div>
    </div>
  </section>

  {reviews_html(depth)}

  <section class="landing-section">
    <div class="section-title"><h2>{GROUP_TITLE[p["kind"]]}</h2></div>
    <div class="chip-grid">{chips}</div>
  </section>

  <section id="faq" class="landing-section faq">
    <div class="section-title"><h2>Частые вопросы</h2></div>
    <div class="questions">{faq}</div>
  </section>

  <section class="landing-section">
    <div class="section-title section-title-split"><h2>Подробнее в блоге</h2><a class="card-link" href="{r("blog/")}">Все статьи <span aria-hidden="true">→</span></a></div>
    <div class="guide-list">{blog}<a href="{r("keisy/")}"><span>Разборы реальных случаев</span><span class="cta-arrow" aria-hidden="true">→</span></a></div>
  </section>

  <section class="landing-section">
    <div class="section-title"><h2>{GROUP_TITLE[other]}</h2></div>
    <div class="chip-grid">{chips2}</div>
  </section>

  <section class="final-call">
    <div><h2>Проверьте свой договор</h2><p>Расчёт бесплатный и занимает пару минут.</p></div>
    {cta(depth, pl + "_footer")}
  </section>
</main>

<footer class="site-footer">
  <div class="wrap footer-inner">
    <div><a class="brand" href="{r("")}"><img class="brand-icon" src="{r("static/brand-mark.png")}" width="38" height="38" alt=""> Мой Возврат</a><p>ИП Стоянов Павел Георгиевич<br>ИНН 771888304488 · ОГРНИП 326774600164773</p></div>
    <div class="footer-links"><a href="{r("blog/")}">Блог</a><a href="{r("offer.html")}">Публичная оферта</a><a href="{r("privacy.html")}">Политика обработки данных</a><a href="{r("consent.html")}">Согласие на обработку данных</a><a href="https://t.me/Pavel_Stoyanov">Связаться с нами</a></div>
  </div>
</footer>
</body>
</html>
"""

def jsonstr(s):
    import json
    return json.dumps(s, ensure_ascii=False)

def lastmod(path):
    """Дата последнего изменения страницы: из git, а для ещё не сохранённых правок — сегодня."""
    git = lambda *a: subprocess.run(["git", "-C", ROOT, *a, "--", path], capture_output=True, text=True).stdout.strip()
    changed = (not git("status", "--porcelain") and git("log", "-1", "--format=%cs")) or datetime.date.today().isoformat()
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:  # статью готовят заранее, поэтому дата в разметке может быть позже
        marked = re.search(r'"dateModified":"([\d-]+)"', f.read())
    return max(changed, marked[1]) if marked else changed

def main():
    for p in PAGES:
        d = os.path.join(ROOT, p["slug"]); os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
            f.write(render(p))
    urls = ["", "keisy/", "blog/"] + [f"blog/{x}" for x in sorted(os.listdir(os.path.join(ROOT, "blog"))) if x.endswith(".html") and x != "index.html"] + [p["slug"] + "/" for p in PAGES]
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        for u in urls:
            page = u if u.endswith(".html") else u + "index.html"
            f.write(f"  <url><loc>{SITE}/{u}</loc><lastmod>{lastmod(page)}</lastmod></url>\n")
        f.write("</urlset>\n")
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(f"User-agent: *\nAllow: /\n{CLEAN_PARAM}\n\nSitemap: {SITE}/sitemap.xml\n")
    print(f"pages: {len(PAGES)}, sitemap urls: {len(urls)}")

if __name__ == "__main__":
    main()
