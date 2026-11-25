//----------------------------------------------------------------------------
//  yc_vmode.sv - tells the framework when the frame rate crosses 55 Hz
//
//  MiSTer's Main program reads the video timing when the framework (hps_io)
//  reports a new one: after the picture's size in pixels changes and the new
//  timing has held for 15 frames. The framework counts the clocks of one
//  frame, the first after the change (`vid_fclks`), and Main reads that count
//  together with the frame time of the last frame (`vid_vtime`); from the two
//  it works out the video clock, and from that and the frame time the phase
//  step of the colour subcarrier and the window of the colour burst. It also
//  chooses the PAL subcarrier below 55 Hz and the NTSC one from 55 Hz up.
//
//  The Video Timing option can reach the board after the count has started:
//  the saved setting arrives from the HPS while the core is already running.
//  The count is then of a native frame (1,754,808 clocks, 54.7 Hz) and the
//  frame time that of a 57 Hz one (1,681,944 clocks): Main gets a video clock
//  of 100.16 MHz instead of 96 MHz and a subcarrier 4.15 % low (3.431 MHz),
//  which a TV cannot lock to: the picture is black and white. The picture
//  size does not change with the option, so the framework never counts again;
//  nor did it when the option was changed during play (and the PAL / NTSC
//  choice stayed that of the first measurement).
//
//  The framework counts again, and Main reads it again once the new timing
//  has held for 15 frames, when `new_vmode` (hps_io) changes. This module
//  toggles it whenever the frame length of the video output goes from one
//  side of 55 Hz to the other: 96 MHz / 55 Hz = 1,745,454.5 clocks, so a
//  frame of 1,745,455 clocks or more is PAL, a shorter one NTSC (native
//  54.7 Hz: 1,754,808 clocks; 57.1 Hz: 1,681,944).
//
//  The frame length is the time between two VSync edges of the same
//  direction, so the polarity of VSync does not matter. The first edge only
//  starts the count and the second gives the first frame, the side to
//  compare the next ones with; a frame longer than 4.2 M clocks (23 Hz) counts
//  as PAL.
//----------------------------------------------------------------------------

module yc_vmode
(
	input  clk,                // video clock, 96 MHz
	input  vs,                 // the core's VSync output (either polarity)
	output reg tog = 1'b0      // hps_io's new_vmode
);

localparam [21:0] FRAME_55HZ = 22'd1745455;   // 96e6 / 55, rounded up

reg [21:0] cnt  = 22'd0;
reg        vs_d = 1'b0;
reg        ntsc = 1'b0;                       // the side of the last frame
reg  [1:0] n    = 2'd0;                       // VSync edges seen, 0, 1, 2 and more

wire       short_frame = (cnt < FRAME_55HZ);

always @(posedge clk) begin
	vs_d <= vs;
	if (~&cnt) cnt <= cnt + 1'd1;
	if (vs & ~vs_d) begin
		cnt <= 22'd1;
		if (n == 2'd0) n <= 2'd1;
		else begin
			n    <= 2'd2;
			ntsc <= short_frame;
			if (n == 2'd2 && short_frame != ntsc) tog <= ~tog;
		end
	end
end

endmodule
