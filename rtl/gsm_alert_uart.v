// GSM UART TX Dispatcher ('A'=Theft Alert, 'L'=Locked, 'U'=Unlocked, 'G'=Locate)
module gsm_alert_uart #(
    parameter integer CLK_FREQ_HZ = 50_000_000,
    parameter integer BAUD_RATE   = 9600
) (
    input  wire       clk,
    input  wire       rst,
    input  wire       send_pulse,
    input  wire [7:0] status_char,
    output reg        gsm_tx,
    output reg        tx_busy
);
    localparam integer CLKS_PER_BIT = CLK_FREQ_HZ / BAUD_RATE;

    localparam [1:0] S_IDLE  = 2'd0;
    localparam [1:0] S_START = 2'd1;
    localparam [1:0] S_DATA  = 2'd2;
    localparam [1:0] S_STOP  = 2'd3;

    reg [1:0]  state   = S_IDLE;
    reg [15:0] clk_cnt = 16'd0;
    reg [2:0]  bit_idx = 3'd0;
    reg [7:0]  tx_reg  = 8'd0;

    always @(posedge clk) begin
        if (rst) begin
            state   <= S_IDLE;
            gsm_tx  <= 1'b1;
            tx_busy <= 1'b0;
            clk_cnt <= 16'd0;
            bit_idx <= 3'd0;
            tx_reg  <= 8'd0;
        end else begin
            case (state)
                S_IDLE: begin
                    gsm_tx <= 1'b1;
                    if (send_pulse) begin
                        tx_reg  <= status_char;
                        tx_busy <= 1'b1;
                        clk_cnt <= 16'd0;
                        state   <= S_START;
                    end else begin
                        tx_busy <= 1'b0;
                    end
                end

                S_START: begin
                    gsm_tx <= 1'b0;
                    if (clk_cnt < CLKS_PER_BIT - 1) begin
                        clk_cnt <= clk_cnt + 16'd1;
                    end else begin
                        clk_cnt <= 16'd0;
                        bit_idx <= 3'd0;
                        state   <= S_DATA;
                    end
                end

                S_DATA: begin
                    gsm_tx <= tx_reg[bit_idx];
                    if (clk_cnt < CLKS_PER_BIT - 1) begin
                        clk_cnt <= clk_cnt + 16'd1;
                    end else begin
                        clk_cnt <= 16'd0;
                        if (bit_idx < 3'd7) begin
                            bit_idx <= bit_idx + 3'd1;
                        end else begin
                            state <= S_STOP;
                        end
                    end
                end

                S_STOP: begin
                    gsm_tx <= 1'b1;
                    if (clk_cnt < CLKS_PER_BIT - 1) begin
                        clk_cnt <= clk_cnt + 16'd1;
                    end else begin
                        clk_cnt <= 16'd0;
                        tx_busy <= 1'b0;
                        state   <= S_IDLE;
                    end
                end
            endcase
        end
    end
endmodule
