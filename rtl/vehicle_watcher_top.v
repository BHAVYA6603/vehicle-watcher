// Top-Level Vehicle Watcher Hardware Security Controller (Verilog HDL)
module vehicle_watcher_top #(
    parameter integer CLK_FREQ_HZ = 50_000_000,
    parameter integer BAUD_RATE   = 9600,
    parameter [15:0]  PASSKEY     = 16'h4829
) (
    input  wire        clk,
    input  wire        rst,
    input  wire        armed,
    input  wire        vibration_sensor,
    input  wire        access_tamper,
    input  wire        gps_fix_valid,
    input  wire        cmd_valid,
    input  wire [1:0]  cmd_op,
    input  wire [15:0] rx_passkey,
    output wire        immobilizer_relay,
    output wire        theft_alert,
    output wire [1:0]  alert_code,
    output wire        auth_error,
    output wire        gsm_tx,
    output wire        gsm_tx_busy,
    output wire        status_led
);
    wire locate_req;
    reg  prev_immob = 1'b0;

    tamper_detector u_tamper (
        .clk              (clk),
        .rst              (rst),
        .armed            (armed),
        .vibration_sensor (vibration_sensor),
        .access_tamper    (access_tamper),
        .gps_fix_valid    (gps_fix_valid),
        .theft_alert      (theft_alert),
        .alert_code       (alert_code)
    );

    immobilizer_fsm #(
        .PASSKEY (PASSKEY)
    ) u_immob (
        .clk         (clk),
        .rst         (rst),
        .cmd_valid   (cmd_valid),
        .cmd_op      (cmd_op),
        .rx_passkey  (rx_passkey),
        .immobilized (immobilizer_relay),
        .auth_error  (auth_error),
        .locate_req  (locate_req)
    );

    always @(posedge clk) begin
        if (rst) begin
            prev_immob <= 1'b0;
        end else begin
            prev_immob <= immobilizer_relay;
        end
    end

    wire immob_changed = (immobilizer_relay != prev_immob);
    wire send_gsm      = theft_alert || locate_req || immob_changed;
    wire [7:0] gsm_char = theft_alert    ? "A" :
                          locate_req     ? "G" :
                          immobilizer_relay ? "L" : "U";

    gsm_alert_uart #(
        .CLK_FREQ_HZ (CLK_FREQ_HZ),
        .BAUD_RATE   (BAUD_RATE)
    ) u_gsm (
        .clk         (clk),
        .rst         (rst),
        .send_pulse  (send_gsm),
        .status_char (gsm_char),
        .gsm_tx      (gsm_tx),
        .tx_busy     (gsm_tx_busy)
    );

    assign status_led = armed && (theft_alert || immobilizer_relay);
endmodule
