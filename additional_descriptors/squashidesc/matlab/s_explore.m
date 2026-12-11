function s_explore( ) 

  %% s_explore
  %   
  %   Plot points ala catart... 
  %
  %   Remark: 
  %   - The dataset and the descriptors must have been prepared. 
  %   
  %   Author: Rémi Mignot, IRCAM, 2026. 
  %   
  %   This file is part of Squashidesc module, 
  %   supported by the AQUA-RIUS project (ANR-22-CE23-0022).
  %   
  clear all  
  squash = bourache.f_import( @Squashidesc ); 
  squash_udisp = squash.p_util_disp; 
  
  
  
  % <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
  % Parameters: 
  
  % Choose the parameter sampling: 
  %   'lsh': Latin Hypercube Samplking, 'swp': sweep, 'all': both.   
  choice_k    = 'all'; 
    % 'lhs'; 'swp'; 'all'; 
  
  % Choose the original sound: 
  % 'male-backing-vocals'; 'nylon-guitar'; 'upright-bass'; 'electric-guitar'; 'drumloop'; 
  snd_name_k  = 'drumloop'; 
  
      
  % Value to recompute the gain... 
  pltp_s.tau_ms = 10; 
  pltp_s.meth_k = 'asym'; 
  % >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
  
  
  % Get the table of computed descriptors
  if evalin( 'base', 'exist(''desc_mp'', ''var'')' )
    desc_mp = evalin('base', 'desc_mp');  
  else
    desc_mp = squash_udisp.f_loaddesc( './data/desc.csv' ); 
    assignin( 'base', 'desc_mp',  desc_mp ); 
    assignin( 'base', 'desc_s',   desc_mp(snd_name_k) ); 
  end
  
  % Extract descriptors for this sound, and plot the descriptor list... 
  desc_s = desc_mp( snd_name_k );   
  disp( fieldnames( desc_s ) )
  
  
  % <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
  % Choose the descriptors for x and y: 
  % x_v     = desc_s.xdb_median;  
  % y_v     = desc_s.expcomp;%xdb_diff_95_05_pct; 
  % x_v     = desc_s.xdb_diff_95_05_pct; %res_db_05ms;
  % y_v     = desc_s.gdb_std_50ms; 
  x_v     = desc_s.h_rmse_db; 
  y_v     = desc_s.xdb_diff_95_05_pct;
  % >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
  
  
  % ------------------------------------------------------------
  % Plot all 
  plt_data_s = squash_udisp.fp_prepareplot( x_v, y_v, desc_s, choice_k ); 

  figure( 1 )
  set( gcf, 'Renderer', 'opengl' )
  set(0,'DefaultFigureWindowStyle','normal')
  clf
  hold on
  
  % plot data, compressor-wise
  n_comp = max(desc_s.plugnum ); 
  for k = 1:n_comp
    squash_udisp.fp_plotcmppts( k, plt_data_s, 40, 1, pltp_s  ); 
  end
  
  % set the callback on pressed keys
  set(gcf, 'KeyPressFcn', squash_udisp.fp_keycllbck );
  
  disp( 'Press any key to continue, and to focus compressor by compressor. ' )
  pause()   
  

  %% -----------------------------------------------------------------------------
  % Focuc the data of compressor  
  figure( 1 )
  n_comp = max(desc_s.plugnum );   
  for k = 1:n_comp  
    h = squash_udisp.fp_plotcmppts( k, plt_data_s, 120, 0.5, pltp_s, true );     
    disp( 'Press any key to focus on the next compressor. ' )
    pause()
    delete( h )
  end
  set(gcf, 'KeyPressFcn', squash_udisp.fp_keycllbck );  
  
  return 
  

  %% -----------------------------------------------------------------------------
  % To focus one compressor offline... ctrl+enter. 
  k = 5;   
  if exist( 'h', 'var' ), 
    delete( h )
  end
  disp( k )
  figure( 1 )
  set(gcf,'Renderer','opengl')
  set(0,'DefaultFigureWindowStyle','normal')
  h = squash_udisp.fp_plotcmppts( k, plt_data_s, 120, 0.5, pltp_s, true ); 
  set(gcf, 'KeyPressFcn', squash_udisp.fp_keycllbck );
  k = k+1;
  % ------------------------------------------------------------------------------
  
end
