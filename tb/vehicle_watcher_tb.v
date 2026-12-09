`timescale 1ns/1ps

module vehicle_watcher_tb;
    reg         clk = 1'b0;
    reg         rst = 1'b1;
    reg         armed = 1'b1;
    reg         vibration_sensor = 1'b0;
    reg         access_tamper = 1'b0;
    reg         gps_fix_valid = 1'b1;
    reg         cmd_valid = 1'b0;
    reg  [1:0]  cmd_op = 2'b00;
    reg  [15:0] rx_passkey = 16'h0000;

    wire        immobilizer_relay;
    wire        theft_alert;
    wire [1:0]  alert_code;
    wire        auth_error;
    wire        gsm_tx;
    wire        gsm_tx_busy;
    wire        status_led;

    vehicle_watcher_top #(
        .CLK_FREQ_HZ (1_000_000),
        .BAUD_RATE   (100_000),
        .PASSKEY     (16'h4829)
    ) dut (
        .clk               (clk),
        .rst               (rst),
        .armed             (armed),
        .vibration_sensor  (vibration_sensor),
        .access_tamper     (access_tamper),
        .gps_fix_valid     (gps_fix_valid),
        .cmd_valid         (cmd_valid),
        .cmd_op            (cmd_op),
        .rx_passkey        (rx_passkey),
        .immobilizer_relay (immobilizer_relay),
        .theft_alert       (theft_alert),
        .alert_code        (alert_code),
        .auth_error        (auth_error),
        .gsm_tx            (gsm_tx),
        .gsm_tx_busy       (gsm_tx_busy),
        .status_led        (status_led)
    );

    always #5 clk = ~clk;

    initial begin
        #30 rst = 1'b0;

        // Vibration tamper event -> triggers GSM alert
        #10 vibration_sensor = 1'b1;
        #20 vibration_sensor = 1'b0;
        repeat (130) @(posedge clk);

        // Wrong passkey LOCK attempt -> blocked with auth_error
        @(negedge clk);
        cmd_valid  = 1'b1;
        cmd_op     = 2'b01;
        rx_passkey = 16'h0000;
        @(negedge clk);
        cmd_valid  = 1'b0;

        // Valid passkey LOCK -> immobilizer_relay = 1
        #20;
        @(negedge clk);
        cmd_valid  = 1'b1;
        cmd_op     = 2'b01;
        rx_passkey = 16'h4829;
        @(negedge clk);
        cmd_valid  = 1'b0;
        repeat (130) @(posedge clk);

        // Valid passkey UNLOCK -> immobilizer_relay = 0
        @(negedge clk);
        cmd_valid  = 1'b1;
        cmd_op     = 2'b10;
        rx_passkey = 16'h4829;
        @(negedge clk);
        cmd_valid  = 1'b0;

        #150 $finish;
    end
endmodule
