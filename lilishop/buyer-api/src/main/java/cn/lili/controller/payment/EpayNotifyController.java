package cn.lili.controller.payment;

import cn.lili.modules.payment.entity.enums.PaymentMethodEnum;
import cn.lili.modules.payment.kit.CashierSupport;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestMethod;
import org.springframework.web.bind.annotation.RestController;

import jakarta.servlet.http.HttpServletRequest;

/**
 * 易支付异步回调。
 *
 * <p>易支付要求商户在收到异步通知后返回纯文本 success，否则会重复通知，
 * 因此这里不复用 CashierController 的 JSON 回调端点。</p>
 *
 * @author Chopper
 * @since 2026-11-28
 */
@Slf4j
@RestController
@RequestMapping("/buyer/payment/cashier/epay")
public class EpayNotifyController {

    @Autowired
    private CashierSupport cashierSupport;

    @RequestMapping(value = "/notify", method = {RequestMethod.GET, RequestMethod.POST},
            produces = "text/plain;charset=UTF-8")
    public String notify(HttpServletRequest request) {
        try {
            cashierSupport.notify(PaymentMethodEnum.EPAY, request);
            return "success";
        } catch (Exception e) {
            log.error("易支付回调处理失败", e);
            return "fail";
        }
    }
}
