from pathlib import Path
from xml.sax.saxutils import escape

LABELS = ["Search", "Product page", "Add to cart", "Cart page"]


def _argument(name, value):
    return (
        f'<elementProp name="{escape(name)}" elementType="HTTPArgument">'
        '<boolProp name="HTTPArgument.always_encode">false</boolProp>'
        f'<stringProp name="Argument.value">{escape(value)}</stringProp>'
        '<stringProp name="Argument.metadata">=</stringProp>'
        '<boolProp name="HTTPArgument.use_equals">true</boolProp>'
        f'<stringProp name="Argument.name">{escape(name)}</stringProp>'
        "</elementProp>"
    )


def _contains(label, text):
    return (
        '<ResponseAssertion guiclass="AssertionGui" testclass="ResponseAssertion" '
        f'testname="{escape(label)}" enabled="true">'
        '<collectionProp name="Asserion.test_strings">'
        f'<stringProp name="1">{escape(text)}</stringProp></collectionProp>'
        '<stringProp name="Assertion.custom_message"></stringProp>'
        '<stringProp name="Assertion.test_field">Assertion.response_data</stringProp>'
        '<boolProp name="Assertion.assume_success">false</boolProp>'
        '<intProp name="Assertion.test_type">2</intProp>'
        "</ResponseAssertion><hashTree/>"
    )


def _sampler(label, method, path, arguments, assertion):
    args = "".join(_argument(name, value) for name, value in arguments)
    return (
        '<HTTPSamplerProxy guiclass="HttpTestSampleGui" testclass="HTTPSamplerProxy" '
        f'testname="{escape(label)}" enabled="true">'
        '<elementProp name="HTTPsampler.Arguments" elementType="Arguments" '
        'guiclass="HTTPArgumentsPanel" testclass="Arguments" '
        'testname="User Defined Variables" enabled="true">'
        f'<collectionProp name="Arguments.arguments">{args}</collectionProp>'
        "</elementProp>"
        f'<stringProp name="HTTPSampler.path">{escape(path)}</stringProp>'
        f'<stringProp name="HTTPSampler.method">{method}</stringProp>'
        '<boolProp name="HTTPSampler.follow_redirects">true</boolProp>'
        '<boolProp name="HTTPSampler.auto_redirects">false</boolProp>'
        '<boolProp name="HTTPSampler.use_keepalive">true</boolProp>'
        '<boolProp name="HTTPSampler.DO_MULTIPART_POST">false</boolProp>'
        "</HTTPSamplerProxy>"
        f"<hashTree>{assertion}</hashTree>"
    )


def build_plan():
    language = "${__P(language,en-gb)}"
    samplers = [
        _sampler(
            LABELS[0],
            "GET",
            "/index.php",
            [
                ("route", "product/search"),
                ("language", language),
                ("search", "${__P(search_term,iphone)}"),
            ],
            _contains("Result lists product", "${__P(product_name,iPhone)}"),
        ),
        _sampler(
            LABELS[1],
            "GET",
            "/index.php",
            [
                ("route", "product/product"),
                ("language", language),
                ("product_id", "${__P(product_id,40)}"),
            ],
            _contains("Page shows product", "${__P(product_name,iPhone)}"),
        ),
        _sampler(
            LABELS[2],
            "POST",
            "/index.php?route=${__P(cart_add_route,checkout/cart.add)}&language="
            "${__P(language,en-gb)}",
            [("product_id", "${__P(product_id,40)}"), ("quantity", "1")],
            _contains("Response reports success", "success"),
        ),
        _sampler(
            LABELS[3],
            "GET",
            "/index.php",
            [("route", "checkout/cart"), ("language", language)],
            _contains("Cart lists product", "${__P(product_name,iPhone)}"),
        ),
    ]
    defaults = (
        '<ConfigTestElement guiclass="HttpDefaultsGui" testclass="ConfigTestElement" '
        'testname="HTTP Request Defaults" enabled="true">'
        '<elementProp name="HTTPsampler.Arguments" elementType="Arguments" '
        'guiclass="HTTPArgumentsPanel" testclass="Arguments" '
        'testname="User Defined Variables" enabled="true">'
        '<collectionProp name="Arguments.arguments"/></elementProp>'
        '<stringProp name="HTTPSampler.domain">${__P(host,localhost)}</stringProp>'
        '<stringProp name="HTTPSampler.port">${__P(port,8080)}</stringProp>'
        '<stringProp name="HTTPSampler.protocol">${__P(protocol,http)}</stringProp>'
        "</ConfigTestElement><hashTree/>"
    )
    cookies = (
        '<CookieManager guiclass="CookiePanel" testclass="CookieManager" '
        'testname="Cookies" enabled="true">'
        '<collectionProp name="CookieManager.cookies"/>'
        '<boolProp name="CookieManager.clearEachIteration">false</boolProp>'
        '<boolProp name="CookieManager.controlledByThreadGroup">false</boolProp>'
        "</CookieManager><hashTree/>"
    )
    timer = (
        '<ConstantTimer guiclass="ConstantTimerGui" testclass="ConstantTimer" '
        'testname="Think time" enabled="true">'
        '<stringProp name="ConstantTimer.delay">${__P(think,300)}</stringProp>'
        "</ConstantTimer><hashTree/>"
    )
    thread_group = (
        '<ThreadGroup guiclass="ThreadGroupGui" testclass="ThreadGroup" '
        'testname="OpenCart users" enabled="true">'
        '<stringProp name="ThreadGroup.on_sample_error">continue</stringProp>'
        '<elementProp name="ThreadGroup.main_controller" elementType="LoopController" '
        'guiclass="LoopControlPanel" testclass="LoopController" '
        'testname="Loop Controller" enabled="true">'
        '<boolProp name="LoopController.continue_forever">false</boolProp>'
        '<stringProp name="LoopController.loops">${__P(loops,20)}</stringProp>'
        "</elementProp>"
        '<stringProp name="ThreadGroup.num_threads">${__P(users,1)}</stringProp>'
        '<stringProp name="ThreadGroup.ramp_time">${__P(ramp,1)}</stringProp>'
        '<boolProp name="ThreadGroup.scheduler">false</boolProp>'
        '<stringProp name="ThreadGroup.duration"></stringProp>'
        '<stringProp name="ThreadGroup.delay"></stringProp>'
        '<boolProp name="ThreadGroup.same_user_on_next_iteration">true</boolProp>'
        "</ThreadGroup>"
        f"<hashTree>{defaults}{cookies}{timer}{''.join(samplers)}</hashTree>"
    )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<jmeterTestPlan version="1.2" properties="5.0" jmeter="5.6.3">'
        "<hashTree>"
        '<TestPlan guiclass="TestPlanGui" testclass="TestPlan" '
        'testname="OpenCart performance" enabled="true">'
        '<boolProp name="TestPlan.functional_mode">false</boolProp>'
        '<boolProp name="TestPlan.tearDown_on_shutdown">true</boolProp>'
        '<boolProp name="TestPlan.serialize_threadgroups">false</boolProp>'
        '<elementProp name="TestPlan.user_defined_variables" elementType="Arguments" '
        'guiclass="ArgumentsPanel" testclass="Arguments" '
        'testname="User Defined Variables" enabled="true">'
        '<collectionProp name="Arguments.arguments"/></elementProp>'
        '<stringProp name="TestPlan.user_define_classpath"></stringProp>'
        "</TestPlan>"
        f"<hashTree>{thread_group}</hashTree>"
        "</hashTree></jmeterTestPlan>"
    )


def write_plan(path):
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(build_plan(), encoding="utf-8")
    return target
