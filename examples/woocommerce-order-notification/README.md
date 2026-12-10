# LoginWA WooCommerce Order Notifications (WordPress)

Self-contained WordPress mu-plugin / code snippet that hooks `woocommerce_order_status_changed` and sends WhatsApp order updates (`on-hold`, `processing`, `completed`, `cancelled`, `refunded`) via `POST https://api.loginwa.com/api/v1/messages/send`.

No third-party Composer dependencies or external gateway servers are required. Uses native WordPress `wp_remote_post()` and WooCommerce `wc_get_logger()`.

## Setup

1. Create a free LoginWA account at [loginwa.com](https://loginwa.com) (100 messages/month free, paid plans at [loginwa.com/pricing](https://loginwa.com/pricing)) and pair your WhatsApp number.
2. Copy [`loginwa-woocommerce-notify.php`](./loginwa-woocommerce-notify.php) into `wp-content/mu-plugins/loginwa-woocommerce-notify.php` (create the `mu-plugins` directory if it does not exist).
3. Add your API key to `wp-config.php`:

```php
define('LOGINWA_API_KEY', 'YOUR_LOGINWA_SECRET_KEY');
define('LOGINWA_DEFAULT_COUNTRY_CODE', '62'); // Optional: country code for local 08... numbers
// define('LOGINWA_DEVICE_ID', 'dev_...');    // Optional: pin a specific WhatsApp device
```

4. Change any WooCommerce order status to **Processing** or **Completed** and verify delivery. Any HTTP or network errors are written to **WooCommerce > Status > Logs** under the `loginwa` log source.

## Customizing Message Copy

Use the `loginwa_wc_order_message` WordPress filter in your theme or custom plugin to customize wording, localize messages, or skip specific statuses by returning an empty string:

```php
add_filter('loginwa_wc_order_message', function (string $message, WC_Order $order, string $status): string {
    if ($status === 'completed') {
        return sprintf(
            'Thanks %s! Order #%s has shipped. Track it in your account.',
            $order->get_billing_first_name(),
            $order->get_order_number()
        );
    }
    return $message;
}, 10, 3);
```

## Useful Links

- Integration Guides: [loginwa.com/integrations](https://loginwa.com/integrations)
- API Documentation: [loginwa.com/docs](https://loginwa.com/docs)
- Pricing: [loginwa.com/pricing](https://loginwa.com/pricing)
