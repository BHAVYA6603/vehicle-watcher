// Tamper Detection & GPS Fix Gate for Vehicle Watcher
module tamper_detector (
    input  wire       clk,
    input  wire       rst,
    input  wire       armed,
    input  wire       vibration_sensor,
    input  wire       access_tamper,
    input  wire       gps_fix_valid,
    output reg        theft_alert,
    output reg  [1:0] alert_code
);
    // alert_code: 2'b00 = NONE, 2'b01 = VIBRATION_TAMPER, 2'b10 = UNAUTHORIZED_ACCESS
    reg vib_prev = 1'b0;
    reg acc_prev = 1'b0;

    wire vib_rise = vibration_sensor && !vib_prev;
    wire acc_rise = access_tamper && !acc_prev;

    always @(posedge clk) begin
        if (rst) begin
            vib_prev    <= 1'b0;
            acc_prev    <= 1'b0;
            theft_alert <= 1'b0;
            alert_code  <= 2'b00;
        end else begin
            vib_prev    <= vibration_sensor;
            acc_prev    <= access_tamper;
            theft_alert <= 1'b0;

            if (armed) begin
                if (acc_rise) begin
                    alert_code  <= 2'b10;
                    theft_alert <= 1'b1;
                end else if (vib_rise) begin
                    alert_code  <= 2'b01;
                    theft_alert <= 1'b1;
                end
            end else begin
                alert_code <= 2'b00;
            end
        end
    end
endmodule
