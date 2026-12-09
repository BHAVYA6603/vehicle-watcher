// Passkey-Authenticated Remote Engine Immobilizer FSM
module immobilizer_fsm #(
    parameter [15:0] PASSKEY = 16'h4829
) (
    input  wire        clk,
    input  wire        rst,
    input  wire        cmd_valid,
    input  wire [1:0]  cmd_op,      // 2'b01 = LOCK, 2'b10 = UNLOCK, 2'b11 = LOCATE
    input  wire [15:0] rx_passkey,
    output reg         immobilized,
    output reg         auth_error,
    output reg         locate_req
);
    localparam [1:0] OP_LOCK   = 2'b01;
    localparam [1:0] OP_UNLOCK = 2'b10;
    localparam [1:0] OP_LOCATE = 2'b11;

    always @(posedge clk) begin
        if (rst) begin
            immobilized <= 1'b0;
            auth_error  <= 1'b0;
            locate_req  <= 1'b0;
        end else begin
            auth_error <= 1'b0;
            locate_req <= 1'b0;

            if (cmd_valid) begin
                if (rx_passkey != PASSKEY) begin
                    auth_error <= 1'b1;
                end else begin
                    case (cmd_op)
                        OP_LOCK:   immobilized <= 1'b1;
                        OP_UNLOCK: immobilized <= 1'b0;
                        OP_LOCATE: locate_req  <= 1'b1;
                        default:   auth_error  <= 1'b1;
                    endcase
                end
            end
        end
    end
endmodule
