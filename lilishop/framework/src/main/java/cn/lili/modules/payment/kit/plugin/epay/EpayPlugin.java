package cn.lili.modules.payment.kit.plugin.epay;

import cn.hutool.core.util.StrUtil;
import cn.hutool.crypto.SecureUtil;
import cn.hutool.json.JSONObject;
import cn.hutool.json.JSONUtil;
import cn.lili.common.enums.ClientTypeEnum;
import cn.lili.common.enums.ResultCode;
import cn.lili.common.enums.ResultUtil;
import cn.lili.common.exception.ServiceException;
import cn.lili.common.vo.ResultMessage;
import cn.lili.modules.order.order.entity.dos.Order;
import cn.lili.modules.order.order.service.OrderService;
import cn.lili.modules.payment.entity.RefundLog;
import cn.lili.modules.payment.entity.enums.PaymentMethodEnum;
import cn.lili.modules.payment.kit.CashierSupport;
import cn.lili.modules.payment.kit.Payment;
import cn.lili.modules.payment.kit.dto.PayParam;
import cn.lili.modules.payment.kit.dto.PaymentSuccessParams;
import cn.lili.modules.payment.kit.params.dto.CashierParam;
import cn.lili.modules.payment.service.PaymentService;
import cn.lili.modules.system.entity.dos.Setting;
import cn.lili.modules.system.entity.dto.payment.EpayPaymentSetting;
import cn.lili.modules.system.entity.enums.SettingEnum;
import cn.lili.modules.system.service.SettingService;
import com.baomidou.mybatisplus.core.conditions.update.LambdaUpdateWrapper;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Component;

import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.math.BigDecimal;
import java.math.RoundingMode;
import java.net.URI;
import java.net.URLEncoder;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.TreeMap;

/**
 * 易支付（第三方聚合支付/码支付）插件。
 *
 * <p>顾客在 H5 收银台选择微信扫码后，后端向易支付网关下单拿到 payurl，
 * 前端跳转到网关收银台完成扫码付款；网关异步回调本插件，验签、核对金额后
 * 复用 lilishop 的 paymentService.success 完成订单状态流转。</p>
 *
 * @author Chopper
 * @since 2026-11-28
 */
@Slf4j
@Component
public class EpayPlugin implements Payment {

    private static final String NOTIFY_PATH = "/buyer/payment/cashier/epay/notify";

    @Autowired
    private CashierSupport cashierSupport;

    @Autowired
    private PaymentService paymentService;

    @Autowired
    private SettingService settingService;

    @Autowired
    private OrderService orderService;

    @Override
    public ResultMessage<Object> h5pay(HttpServletRequest request, HttpServletResponse response, PayParam payParam) {
        try {
            EpayPaymentSetting setting = epaySetting();
            CashierParam cashierParam = cashierSupport.cashierParam(payParam);

            String outTradeNo = buildOutTradeNo(payParam);
            String money = toMoney(cashierParam.getPrice());

            Map<String, String> params = new LinkedHashMap<>();
            params.put("pid", setting.getPid());
            params.put("out_trade_no", outTradeNo);
            params.put("name", StrUtil.blankToDefault(cashierParam.getTitle(), "商城订单"));
            params.put("money", money);
            params.put("type", StrUtil.blankToDefault(setting.getPayType(), "wxpay"));
            params.put("notify_url", resolveNotifyUrl(request, setting));
            if (StrUtil.isNotBlank(setting.getReturnUrl())) {
                params.put("return_url", setting.getReturnUrl());
            }
            params.put("clientip", request.getRemoteAddr());
            params.put("device", StrUtil.blankToDefault(setting.getDevice(), "mobile"));
            params.put("param", "");
            params.put("sign", sign(params, setting.getKey()));
            params.put("sign_type", "MD5");

            String body = postForm(setting.getGatewayUrl() + "/mapi.php", params);
            JSONObject json = JSONUtil.parseObj(body);
            Integer code = json.getInt("code");
            String payUrl = json.getStr("payurl");
            if (code == null || code != 1 || StrUtil.isBlank(payUrl)) {
                log.error("易支付下单失败，网关返回：{}", body);
                throw new ServiceException(ResultCode.PAY_ERROR);
            }

            updateOrderPayNo(payParam, outTradeNo);
            log.info("易支付下单成功，订单：{}，网关单号：{}", payParam.getSn(), outTradeNo);
            return ResultUtil.data(payUrl);
        } catch (ServiceException e) {
            throw e;
        } catch (Exception e) {
            log.error("易支付下单异常", e);
            throw new ServiceException(ResultCode.PAY_ERROR);
        }
    }

    /**
     * 易支付异步回调（网关回调地址见 NOTIFY_PATH）。
     * 校验签名、支付状态、金额后完成订单支付；失败抛出异常，由控制器返回 fail。
     */
    @Override
    public void notify(HttpServletRequest request) {
        try {
            EpayPaymentSetting setting = epaySetting();
            Map<String, String> params = readParams(request);

            String sign = params.get("sign");
            if (StrUtil.isBlank(sign)) {
                log.warn("易支付回调缺少签名：{}", params);
                throw new ServiceException(ResultCode.PAY_ERROR);
            }
            if (!sign(params, setting.getKey()).equalsIgnoreCase(sign)) {
                log.warn("易支付回调签名错误：{}", params);
                throw new ServiceException(ResultCode.PAY_ERROR);
            }

            String tradeStatus = params.get("trade_status");
            if (!"TRADE_SUCCESS".equalsIgnoreCase(tradeStatus) && !"SUCCESS".equalsIgnoreCase(tradeStatus)) {
                log.warn("易支付回调状态非成功：{}", tradeStatus);
                throw new ServiceException(ResultCode.PAY_ERROR);
            }

            String outTradeNo = params.get("out_trade_no");
            PayParam payParam = parseOutTradeNo(outTradeNo);

            // 幂等：已经支付完成的通知直接返回成功
            if (Boolean.TRUE.equals(cashierSupport.paymentResult(payParam))) {
                log.info("易支付重复回调，订单已支付：{}", outTradeNo);
                return;
            }

            CashierParam cashierParam = cashierSupport.cashierParamWithoutUser(payParam);
            if (cashierParam == null) {
                throw new ServiceException(ResultCode.PAY_CASHIER_ERROR);
            }

            BigDecimal paid = new BigDecimal(params.get("money")).setScale(2, RoundingMode.HALF_UP);
            BigDecimal expected = BigDecimal.valueOf(cashierParam.getPrice()).setScale(2, RoundingMode.HALF_UP);
            if (paid.compareTo(expected) != 0) {
                log.error("易支付回调金额不一致，应付：{}，实付：{}，订单：{}", expected, paid, outTradeNo);
                throw new ServiceException(ResultCode.PAY_INCONSISTENT_ERROR);
            }

            String tradeNo = StrUtil.blankToDefault(params.get("trade_no"), outTradeNo);
            PaymentSuccessParams successParams = new PaymentSuccessParams(
                    PaymentMethodEnum.EPAY.name(), tradeNo, paid.doubleValue(), payParam);
            paymentService.success(successParams);
            log.info("易支付支付成功：订单：{}，网关单号：{}", outTradeNo, tradeNo);
        } catch (ServiceException e) {
            throw e;
        } catch (Exception e) {
            log.error("易支付回调异常", e);
            throw new ServiceException(ResultCode.PAY_ERROR);
        }
    }

    @Override
    public void callBack(HttpServletRequest request) {
        notify(request);
    }

    @Override
    public void refund(RefundLog refundLog) {
        log.warn("易支付暂不支持自动退款，退款单：{}", refundLog.getOrderSn());
    }

    private EpayPaymentSetting epaySetting() {
        Setting setting = settingService.get(SettingEnum.EPAY_PAYMENT.name());
        if (setting == null || StrUtil.isBlank(setting.getSettingValue())) {
            throw new ServiceException(ResultCode.EPAY_NOT_SETTING);
        }
        EpayPaymentSetting epayPaymentSetting = JSONUtil.toBean(setting.getSettingValue(), EpayPaymentSetting.class);
        if (StrUtil.isBlank(epayPaymentSetting.getGatewayUrl())
                || StrUtil.isBlank(epayPaymentSetting.getPid())
                || StrUtil.isBlank(epayPaymentSetting.getKey())) {
            throw new ServiceException(ResultCode.EPAY_NOT_SETTING);
        }
        return epayPaymentSetting;
    }

    /**
     * 订单号编码：订单类型首字母 + 业务单号，回调时可直接反解。
     */
    private String buildOutTradeNo(PayParam payParam) {
        String orderType = payParam.getOrderType();
        if (StrUtil.isBlank(orderType) || StrUtil.isBlank(payParam.getSn())) {
            throw new ServiceException(ResultCode.PAY_ERROR);
        }
        return orderType.charAt(0) + payParam.getSn();
    }

    private PayParam parseOutTradeNo(String outTradeNo) {
        if (StrUtil.isBlank(outTradeNo) || outTradeNo.length() < 2) {
            throw new ServiceException(ResultCode.PAY_ERROR);
        }
        String orderType = switch (outTradeNo.charAt(0)) {
            case 'O' -> "ORDER";
            case 'T' -> "TRADE";
            case 'R' -> "RECHARGE";
            default -> throw new ServiceException(ResultCode.PAY_ERROR);
        };
        PayParam payParam = new PayParam();
        payParam.setOrderType(orderType);
        payParam.setSn(outTradeNo.substring(1));
        payParam.setClientType(ClientTypeEnum.H5.name());
        return payParam;
    }

    private String resolveNotifyUrl(HttpServletRequest request, EpayPaymentSetting setting) {
        if (StrUtil.isNotBlank(setting.getNotifyUrl())) {
            return setting.getNotifyUrl();
        }
        return request.getScheme() + "://" + request.getServerName() + ":" + request.getServerPort() + NOTIFY_PATH;
    }

    private String toMoney(Double price) {
        return BigDecimal.valueOf(price).setScale(2, RoundingMode.HALF_UP).toPlainString();
    }

    private Map<String, String> readParams(HttpServletRequest request) {
        Map<String, String> params = new LinkedHashMap<>();
        for (Map.Entry<String, String[]> entry : request.getParameterMap().entrySet()) {
            String[] values = entry.getValue();
            if (values != null && values.length > 0 && StrUtil.isNotBlank(values[0])) {
                params.put(entry.getKey(), values[0]);
            }
        }
        return params;
    }

    /**
     * 易支付 V1 签名：去掉 sign/sign_type 和空值，按参数名 ASCII 升序拼 k=v&...，末尾拼密钥后小写 MD5。
     */
    private String sign(Map<String, String> params, String key) {
        TreeMap<String, String> sorted = new TreeMap<>();
        for (Map.Entry<String, String> entry : params.entrySet()) {
            String name = entry.getKey();
            String value = entry.getValue();
            if ("sign".equals(name) || "sign_type".equals(name) || StrUtil.isBlank(value)) {
                continue;
            }
            sorted.put(name, value);
        }
        StringBuilder sb = new StringBuilder();
        for (Map.Entry<String, String> entry : sorted.entrySet()) {
            if (sb.length() > 0) {
                sb.append('&');
            }
            sb.append(entry.getKey()).append('=').append(entry.getValue());
        }
        sb.append(key);
        return SecureUtil.md5(sb.toString());
    }

    private String postForm(String url, Map<String, String> params) throws Exception {
        StringBuilder body = new StringBuilder();
        for (Map.Entry<String, String> entry : params.entrySet()) {
            if (body.length() > 0) {
                body.append('&');
            }
            body.append(URLEncoder.encode(entry.getKey(), StandardCharsets.UTF_8))
                    .append('=')
                    .append(URLEncoder.encode(entry.getValue(), StandardCharsets.UTF_8));
        }
        HttpClient client = HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(10)).build();
        HttpRequest request = HttpRequest.newBuilder(URI.create(url))
                .timeout(Duration.ofSeconds(15))
                .header("Content-Type", "application/x-www-form-urlencoded;charset=UTF-8")
                .POST(HttpRequest.BodyPublishers.ofString(body.toString(), StandardCharsets.UTF_8))
                .build();
        HttpResponse<String> response = client.send(request, HttpResponse.BodyHandlers.ofString(StandardCharsets.UTF_8));
        return response.body();
    }

    private void updateOrderPayNo(PayParam payParam, String outTradeNo) {
        if ("ORDER".equals(payParam.getOrderType())) {
            orderService.update(new LambdaUpdateWrapper<Order>()
                    .eq(Order::getSn, payParam.getSn())
                    .set(Order::getPayOrderNo, outTradeNo));
        } else if ("TRADE".equals(payParam.getOrderType())) {
            orderService.update(new LambdaUpdateWrapper<Order>()
                    .eq(Order::getTradeSn, payParam.getSn())
                    .set(Order::getPayOrderNo, outTradeNo));
        }
    }
}
