function fp_print_sig( x_v, y_v, xg_v, g_v, ggold_v, sr_hz )

  %% fp_print_sig( x_v, y_v, xg_v, g_v, ggold_v, sr_hz )
  %   
  %   Plot the signal to the figure.
  %     
  %   Author: Rémi Mignot, IRCAM, 2026. 
  %   
  %   This file is part of Squashidesc module, 
  %   supported by the AQUA-RIUS project (ANR-22-CE23-0022).
  %   
  
  t_ms_v = ( 0:length(x_v)-1 ) /sr_hz * 1000;
  xlim_v = [ 0, t_ms_v(end) ];  
    % [1308.6 1683.8]; % [386.57 496.86]; % [2009.5 2050.6]; % 
  
  legend_kc = {};
  clf
  ax(1) = subplot( 311 );
  hold on

  if ~all( isnan(ggold_v) ) && any( ggold_v ~= 1 ) 
    plot( t_ms_v, db( ggold_v ), 'b', 'linewidth', 1 )
    legend_kc{end+1} = 'Generated';
  end

  plot( t_ms_v, db( g_v ), 'r' )
  legend_kc{end+1} = 'Predicted'; 

  % plot( t_ms_v, db( gfilt_v ), 'c' )
  xlim( xlim_v )
  title( 'Gain' )
  legend( legend_kc{:} )
  grid


  ax(2) = subplot( 312 );
  plot( t_ms_v, x_v, '-',   'linewidth', .5, 'color', [1 1 1]*.75 ) 
  hold on
  plot( t_ms_v, y_v, 'b', 'linewidth', 2 ) 
  plot( t_ms_v, xg_v, 'r-.', 'linewidth', .5 ) 
  xlim( xlim_v )
  ylim_v = ylim();
  title( 'Signal' )
  legend( 'Original', 'Generated', 'Predicted' )
  grid
  
  
  r_v   = y_v - xg_v; 
  ax(3) = subplot( 313 );
  plot( t_ms_v, r_v, 'k' ) 
  xlim( xlim_v )
  ylim( ylim_v )
  title( 'Residual' )
  grid

  err = db( sqrt( sum( (xg_v - y_v).^2 ) / sum( y_v.^2 ) ) ); 
  legend( sprintf( 'RMS error: %0.3g (db)', err ) )

  linkaxes(ax,'x')
  %%
end
