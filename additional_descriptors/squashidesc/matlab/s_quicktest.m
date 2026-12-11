%% s_quicktest
%    
%   Quick test of the gain prediction of compressors... 
%   
%   Author: Rémi Mignot, IRCAM, 2026. 
%     
%   This file is part of Squashidesc module, 
%   supported by the AQUA-RIUS project (ANR-22-CE23-0022).
%   

% clear all
squash = bourache.f_import( @Squashidesc ); 
squash_ucore = squash.p_util_core; 
squash_udisp = squash.p_util_disp; 


% <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
% Choose the sound: 
snd_name_k = 'nylon-guitar'; % 'drumloop'; 'nylon-guitar'; 'male-backing-vocals'; %
cmp_name_k = 'w1limiter'; 'attractor'; 'mine'; 
      % 'attractor'; 'w1limiter'; 'britpressor'; 'attractor'; 
      % 'busterse'; 'molotok'; 
gen_num  = 44; 61; 52; 61; 0; 59; 
% >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>


% Load the original sound file... 
path_s = squash_ucore.f_getpath(); 
ori_sound_path_pth  = path_s.audio_dir_ori_pth + snd_name_k + '.wav'; 
[ x_v, sr_hz ] = shadoks.f_wavread( ori_sound_path_pth.M_path() ); 
x_v   = mean( x_v, 2 ); 
x0_v  = x_v; 

% Load the generated sound file
if ~strcmp( cmp_name_k, 'mine' )
  gen_num_k = sprintf( '%2.2i', gen_num );  
  gen_sound_path_k  ...
    = sprintf( './generated-raw/%s/%s_%s_%s.wav', ...
               snd_name_k, cmp_name_k, gen_num_k, snd_name_k ); 
             
  y_v     = squash_ucore.f_loadgen( gen_sound_path_k, sr_hz ); 
  ggold_v = ones( size( y_v ) );    % unknown true gain... 
else
    
  % My compressor for test
  noise_lvl_db = +Inf; 
  compest_param_s.att_time_ms = 1; 
  compest_param_s.rel_time_ms = 10; 
  compest_param_s.ratio       = 2; 
  compest_param_s.thre_db     = -40; 
  [ y_v, ggold_v ] = squash.f_compress( x_v, sr_hz, compest_param_s ); 
  
  n_y     = length( y_v );
  norm_y  = sqrt( sum( y_v.^2 )/ n_y );
  y_v     = y_v +  10^(-noise_lvl_db/20) * norm_y * randn( size(y_v) ); 
end


% Correct the signals (shift...)
[ x_v, y_v, ggold_v ] = squash.f_correct( x_v, y_v, sr_hz, ggold_v, false );     


%% -----------------------------------------------------------------------------
% Estimate the gain 

% <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
% PARAMETERS 
clear filt_param_s
filt_param_s.win_opt_k   = 'asym'; 
% filt_param_s.win_opt_c   = { 'sqrt' }; 
filt_param_s.square_b    = true; 

% For smpl
filt_param_s.filt_siz_ms = 10; 

% For asym 
filt_param_s.filt_neg_siz_ms = 10;
filt_param_s.filt_pos_siz_ms = 0; 

% For ar
filt_param_s.tau_ms = 10; 
% >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

% Decompression, and gain estimation
[ xg_v, g_v ] = squash.f_decomp( x_v, y_v, sr_hz, filt_param_s); 


% ==============================================================================
% Print the results: 
squash_udisp.fp_print_sig( x_v, y_v, xg_v, g_v, ggold_v, sr_hz )
% ==============================================================================


if false
  shadoks.f_playsound( y_v, sr_hz )
%   shadoks.f_playsound( xg_v, sr_hz )
%   
%   shadoks.f_playsound( xg_v - y_v, sr_hz )
end

